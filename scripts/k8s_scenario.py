"""통합 장애 시나리오(K8S-MIX): 지연 → 오류·서버 삭제 → 요청 증가를 이어서 걸고 자동 복구와 자동 확장을 확인한다.

실행: python3 scripts/k8s_scenario.py   (start_k8s.sh 로 켠 상태, 약 6분)
요청은 모두 Django API 로 보내므로 Redis · Worker · AI · DB 까지 실제 코드가 부하를 받는다.
Pod 를 늘리는 명령은 없다. 05-ai.yaml 은 1개이고, 늘리고 줄이는 것은 11-hpa.yaml 이 한다.
"""
import argparse
import concurrent.futures
import json
import random
import re
import subprocess
import sys
import threading
import time
import urllib.request
from collections import Counter

from smoke_test import request

PROFILE = "ai-monitoring-k8s"
KUBECTL = ["minikube", "-p", PROFILE, "kubectl", "--", f"--context={PROFILE}", "-n", "ai-lab"]
HPA = "k8s-monitoring/11-hpa.yaml"
DELAY_MS, ERROR_RATE = 2000, 0.3   # 모니터링 실험 C 의 지연, D 의 오류 확률과 같은 값
START = time.monotonic()


def say(message):
    print(f"{time.strftime('%H:%M:%S')} +{time.monotonic() - START:5.0f}초  {message}", flush=True)


def k(*args, check=True):
    return subprocess.run([*KUBECTL, *args], capture_output=True, text=True, check=check).stdout


def ai_pods():
    """AI Pod 이름 → 준비 여부. 종료 중인 Pod 는 뺀다."""
    pods = {}
    for item in json.loads(k("get", "pods", "-l", "app=ai", "-o", "json"))["items"]:
        if "deletionTimestamp" not in item["metadata"]:
            conditions = item["status"].get("conditions", [])
            pods[item["metadata"]["name"]] = any(c["type"] == "Ready" and c["status"] == "True" for c in conditions)
    return pods


def hpa_state():
    """HPA 가 본 CPU 사용률(%)과 정한 Pod 수"""
    status = json.loads(k("get", "hpa", "ai", "-o", "json")).get("status", {})
    metrics = status.get("currentMetrics") or [{}]
    cpu = metrics[0].get("resource", {}).get("current", {}).get("averageUtilization")
    return cpu, status.get("desiredReplicas", 0)


def queue_length(base):
    with urllib.request.urlopen(f"{base}/pipeline-metrics", timeout=5) as res:
        found = re.search(r"^lab_redis_queue_depth(?:\{.*\})? ([\d.e+]+)", res.read().decode(), re.M)
    return int(float(found.group(1))) if found else None


class Watcher(threading.Thread):
    """Pod 수 · CPU · 큐를 계속 기록한다. 값이 바뀐 때와 15초마다 한 줄씩 출력한다."""

    def __init__(self, base):
        super().__init__(daemon=True)
        self.base, self.done = base, threading.Event()
        self.history = []   # (시각, 준비된 Pod 수, HPA 가 정한 수)
        self.max_queue = 0

    def run(self):
        last, printed = None, 0
        while not self.done.is_set():
            try:
                ready, (cpu, desired), queue = sum(ai_pods().values()), hpa_state(), queue_length(self.base)
            except Exception as error:
                say(f"조회 실패, 다시 시도: {type(error).__name__}")
                self.done.wait(2)
                continue
            now = time.monotonic()
            self.history.append((now, ready, desired))
            self.max_queue = max(self.max_queue, queue or 0)
            if (ready, desired) != last or now - printed >= 15:
                say(f"AI Pod 준비 {ready}개 / HPA 목표 {desired}개 | CPU {cpu}% (기준 50%) | 큐 {queue}건")
                last, printed = (ready, desired), now
            self.done.wait(2)

    def wait_for(self, condition, limit):
        end = time.monotonic() + limit
        while time.monotonic() < end:
            if self.history and condition(self.history[-1]):
                return True
            time.sleep(1)
        return False


class Load:
    """검사를 보내고 결과를 모은다. 일부러 낸 오류와 그렇지 않은 실패를 구분한다."""

    def __init__(self, base):
        self.base, self.jobs, self.rejected = base, {}, 0

    def submit(self, delay_ms, force_error):
        try:
            code, job = request(self.base, "/api/jobs/",
                                {"sample": "rocket", "delay_ms": delay_ms, "force_error": force_error})
            if code != 202:
                raise RuntimeError(code)
            self.jobs[job["id"]] = force_error
        except Exception:
            self.rejected += 1

    def send(self, count, rate=None, delay_ms=0, error_rate=0.0, workers=4):
        """rate 가 있으면 1초에 그만큼, 없으면 동시 4개로 바로 보낸다."""
        start = time.monotonic()
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            for i in range(count):
                if rate:
                    time.sleep(max(0.0, start + i / rate - time.monotonic()))
                pool.submit(self.submit, delay_ms, random.random() < error_rate)

    def results(self, ids, limit):
        """작업이 끝날 때까지 기다려 (정상 성공, 의도한 실패, 의도하지 않은 실패, 미완료) 건수를 센다."""
        count, pending, end = Counter(), set(ids), time.monotonic() + limit

        def check(job_id):
            try:
                return job_id, request(self.base, f"/api/jobs/{job_id}/")[1]["status"]
            except Exception:
                return job_id, None

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            while pending and time.monotonic() < end:
                for job_id, status in pool.map(check, list(pending)):
                    if status in ("SUCCESS", "FAILURE"):
                        pending.discard(job_id)
                        intended = self.jobs[job_id]
                        count["ok" if status == "SUCCESS" else "intended" if intended else "lost"] += 1
                if pending:
                    time.sleep(1)
        return count["ok"], count["intended"], count["lost"], len(pending)


def show(name, result):
    say(f"{name} 결과: 성공 {result[0]} / 의도한 오류 {result[1]} / 의도하지 않은 실패 {result[2]} / 미완료 {result[3]}")


def scenario(args, watcher, load):
    checks = []

    say(f"[1단계] AI 지연: 30건, 추가 지연 {DELAY_MS / 1000:.0f}초 (실험 C 조건)")
    load.send(30, delay_ms=DELAY_MS)
    slow = load.results(list(load.jobs), 90)
    show("1단계", slow)
    checks.append(("지연 30건 모두 성공", slow[0] == 30))

    say(f"[2단계] 요청 증가 + 오류: 초당 {args.rate}건 × {args.seconds}초, 오류 확률 {ERROR_RATE:.0%} (실험 D 조건)")
    before = set(load.jobs)
    sender = threading.Thread(target=load.send, args=(args.rate * args.seconds,),
                              kwargs={"rate": args.rate, "error_rate": ERROR_RATE, "workers": 8})
    sender.start()
    time.sleep(10)

    old = ai_pods()
    say(f"[3단계] AI Pod 강제 삭제: {', '.join(old)}")
    deleted = time.monotonic()
    k("delete", "pod", *old, "--force", "--grace-period=0")
    recovered = None
    while time.monotonic() - deleted < 60:
        if any(ready for name, ready in ai_pods().items() if name not in old):
            recovered = time.monotonic() - deleted
            break
        time.sleep(0.3)
    say(f"새 AI Pod 준비: {recovered:.1f}초" if recovered else "60초 안에 복구되지 않음")
    checks.append(("삭제한 AI Pod 자동 복구", recovered is not None))

    scaled = watcher.wait_for(lambda h: h[1] >= 2 and h[2] >= 2, args.seconds)
    say("AI Pod 가 자동으로 2개가 됨" if scaled else "부하 중 자동 확장 미관찰")
    checks.append(("AI Pod 1 → 2개 자동 확장", scaled))
    sender.join()

    say("부하 종료, 남은 작업 확인")
    mixed = load.results([j for j in list(load.jobs) if j not in before], 180)
    show("2~3단계", mixed)
    checks.append(("접수 거절 0건", load.rejected == 0))
    checks.append(("의도하지 않은 실패·미완료 0건", mixed[2] == mixed[3] == 0))

    say("[4단계] 부하가 끝난 뒤 1개로 줄어드는지 확인")
    shrunk = scaled and watcher.wait_for(lambda h: h[1] == 1 and h[2] == 1, 240)
    say("AI Pod 가 자동으로 1개로 돌아옴" if shrunk else "자동 축소 미관찰")
    checks.append(("AI Pod 2 → 1개 자동 축소", shrunk))
    return checks


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="http://localhost:18000")
    p.add_argument("--rate", type=int, default=12, help="2단계의 초당 요청 수")
    p.add_argument("--seconds", type=int, default=150, help="2단계의 길이")
    args = p.parse_args()

    if json.loads(k("get", "hpa", "-o", "json"))["items"]:
        sys.exit("이미 HPA 가 있습니다. 다른 실험이 끝났는지 확인하세요.")
    spec = json.loads(k("get", "deployment", "ai", "-o", "json"))["spec"]["replicas"]
    if spec != 1 or list(ai_pods().values()) != [True]:
        sys.exit("AI Pod 가 1개이고 준비된 상태에서 시작해야 합니다.")
    say("시작 상태: Deployment replicas 1, AI Pod 1개")

    k("apply", "-f", HPA)
    watcher, load = Watcher(args.base), Load(args.base)
    watcher.start()
    try:
        checks = scenario(args, watcher, load)
        events = k("get", "events", "--field-selector", "involvedObject.kind=HorizontalPodAutoscaler,reason=SuccessfulRescale",
                   "-o", "custom-columns=T:.lastTimestamp,M:.message", "--no-headers")
        print("\nHPA 기록\n" + events)
    finally:
        # 다른 실험에 영향을 주지 않도록 처음 상태로 되돌린다.
        watcher.done.set()
        watcher.join(timeout=20)
        k("delete", "-f", HPA, "--ignore-not-found", check=False)
        k("scale", "deployment/ai", "--replicas=1", check=False)

    print(f"큐 최대 {watcher.max_queue}건, 전체 요청 {len(load.jobs)}건")
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
