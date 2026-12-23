"""HPA 실험용 부하. 클러스터 안 임시 Pod(ai-load)에서 FastAPI 를 직접 호출한다.

실행: k -n ai-lab exec -i ai-load -- python - < scripts/k8s_hpa_load.py
"""
import concurrent.futures
import json
import time
import urllib.request

URL = "http://ai:8001/predict"
SECONDS = 180
CONCURRENCY = 4
# 인위적 지연·오류 없이 실제 추론만 반복해 CPU 를 쓰게 한다.
PAYLOAD = json.dumps({"sample": "rocket", "delay_ms": 0, "force_error": False}).encode()


def predict(timeout):
    req = urllib.request.Request(URL, data=PAYLOAD, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        res.read()


def load(end):
    ok = fail = 0
    while time.monotonic() < end:
        try:
            predict(timeout=10)
            ok += 1
        except Exception:
            fail += 1
            time.sleep(0.2)
    return ok, fail


def main():
    predict(timeout=15)  # 연결이 안 되면 부하를 시작하지 않고 바로 종료
    end = time.monotonic() + SECONDS
    with concurrent.futures.ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
        results = list(pool.map(load, [end] * CONCURRENCY))
    print("AI HTTP success:", sum(r[0] for r in results))
    print("AI HTTP failure:", sum(r[1] for r in results))


if __name__ == "__main__":
    main()
