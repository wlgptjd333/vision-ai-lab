"""Kubernetes Grafana 에 데이터 소스·대시보드·Discord 알림을 등록한다.

- 여러 번 실행해도 같은 항목을 덮어쓴다. 등록 후 Grafana 화면에서 수정할 수 있다.
- Webhook URL 은 실행할 때 입력받아 Grafana 에만 저장한다. 파일·Git 에 적지 않는다.
  그냥 Enter 를 누르면 데이터 소스와 대시보드만 등록한다.

실행: python3 scripts/setup_grafana_k8s.py
"""
import argparse
import base64
import getpass
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

DASHBOARD = Path(__file__).resolve().parent.parent / "monitoring/grafana/ai-pipeline-dashboard.json"
FOLDER_UID = "ai-monitoring"
RECEIVER = "discord-ai-alerts"
GROUP = "ai-alert-10s"
# monitoring/grafana/alert-rules.yaml 과 같은 식 (M05 추가 지연시간, 최근 1분 평균)
EXPR = """sum(rate(lab_stage_duration_seconds_sum{job="ai",stage="ai_delay"}[1m]))
/
clamp_min(sum(rate(lab_stage_duration_seconds_count{job="ai",stage="ai_delay"}[1m])), 0.000001)"""

RULE = {
    "uid": "ai-additional-delay-high",
    "title": "AI_Additional_Delay_High",
    "orgID": 1,
    "folderUID": FOLDER_UID,
    "ruleGroup": GROUP,
    "condition": "C",
    "data": [
        {
            "refId": "A",
            "relativeTimeRange": {"from": 600, "to": 0},
            "datasourceUid": "prometheus",
            "model": {"refId": "A", "editorMode": "code", "expr": EXPR, "instant": True, "range": False},
        },
        {
            "refId": "C",
            "relativeTimeRange": {"from": 0, "to": 0},
            "datasourceUid": "__expr__",
            "model": {
                "refId": "C",
                "type": "threshold",
                "expression": "A",
                "conditions": [{"evaluator": {"type": "gt", "params": [1]}}],
            },
        },
    ],
    "for": "0s",
    "noDataState": "NoData",
    "execErrState": "Error",
    "isPaused": False,
    "annotations": {
        "summary": "[K8s] AI 검사 처리 지연 감지",
        "description": "최근 1분 평균 추가 지연시간이 1초를 초과했습니다. Kubernetes Grafana에서 "
                       "AI 처리·추가 지연시간, Redis 큐 길이 및 Worker 대기시간을 확인하세요.",
    },
    "notification_settings": {
        "receiver": RECEIVER,
        "group_wait": "5s",
        "group_interval": "5m",
        "repeat_interval": "4h",
    },
}


class Grafana:
    def __init__(self, base, user, password):
        self.base = base.rstrip("/")
        self.auth = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()

    def call(self, method, path, body=None, allow=()):
        """(상태 코드, 응답 JSON). allow 에 없는 오류 코드는 응답 내용과 함께 종료한다."""
        req = urllib.request.Request(
            self.base + path,
            method=method,
            data=None if body is None else json.dumps(body).encode(),
            headers={
                "Authorization": self.auth,
                "Content-Type": "application/json",
                "X-Disable-Provenance": "true",  # 등록 후 화면에서도 수정 가능
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as res:
                return res.status, json.loads(res.read() or b"null")
        except urllib.error.HTTPError as exc:
            if exc.code in allow:
                return exc.code, None
            raise SystemExit(f"실패: {method} {path} → {exc.code} {exc.read().decode(errors='replace')}")
        except urllib.error.URLError as exc:
            raise SystemExit(f"Grafana 에 연결할 수 없습니다 ({self.base}): {exc.reason}")


def setup_datasource(g):
    body = {"name": "prometheus", "uid": "prometheus", "type": "prometheus",
            "access": "proxy", "url": "http://prometheus:9090", "isDefault": True}
    code, _ = g.call("GET", "/api/datasources/uid/prometheus", allow=(404,))
    if code == 404:
        g.call("POST", "/api/datasources", body)
    else:
        g.call("PUT", "/api/datasources/uid/prometheus", body)


def setup_folder(g):
    code, _ = g.call("GET", f"/api/folders/{FOLDER_UID}", allow=(404,))
    if code == 404:
        g.call("POST", "/api/folders", {"uid": FOLDER_UID, "title": "AI Monitoring"})


def setup_dashboard(g):
    dashboard = json.loads(DASHBOARD.read_text(encoding="utf-8"))
    dashboard["id"] = None
    dashboard["title"] = "AI Pipeline Monitoring - Kubernetes"
    g.call("POST", "/api/dashboards/db", {"dashboard": dashboard, "folderUid": FOLDER_UID, "overwrite": True})
    return dashboard["uid"]


def setup_alert(g, webhook):
    body = {"name": RECEIVER, "type": "discord", "settings": {"url": webhook}, "disableResolveMessage": False}
    path = "/api/v1/provisioning/contact-points"
    _, points = g.call("GET", path)
    uid = next((p["uid"] for p in points if p["name"] == RECEIVER), None)
    if uid:
        g.call("PUT", f"{path}/{uid}", body)
    else:
        g.call("POST", path, body)
    g.call("PUT", f"/api/v1/provisioning/folder/{FOLDER_UID}/rule-groups/{GROUP}",
           {"title": GROUP, "folderUid": FOLDER_UID, "interval": 10, "rules": [RULE]})


def check_webhook(webhook):
    """주소가 살아 있는지 확인한다. GET 은 정보만 조회하고 메시지를 보내지 않는다."""
    # 앞뒤에 다른 글자가 붙거나 두 번 붙여 넣은 주소를 걸러낸다. 주소는 출력하지 않는다.
    if not re.fullmatch(r"https://(?:\w+\.)?discord(?:app)?\.com/api/webhooks/\d+/[\w-]+", webhook):
        raise SystemExit(f"Discord Webhook 주소 형식이 아닙니다 (입력 길이 {len(webhook)}자). 웹후크 URL 복사 버튼으로 다시 복사하세요.")
    req = urllib.request.Request(webhook, headers={"User-Agent": "ai-monitoring-lab"})
    try:
        with urllib.request.urlopen(req, timeout=15):
            print("Webhook 주소 확인: 정상")
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"Discord 가 주소를 거부했습니다 (HTTP {exc.code}). 삭제됐거나 잘못 복사한 주소입니다.") from None
    except urllib.error.URLError as exc:
        raise SystemExit(f"Discord 에 연결할 수 없습니다: {exc.reason}") from None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="http://localhost:13000")
    p.add_argument("--user", default="admin")
    a = p.parse_args()
    # 기본값은 k8s-monitoring/01-config.yaml 의 로컬용 초기 비밀번호
    g = Grafana(a.base, a.user, os.getenv("GRAFANA_ADMIN_PASSWORD", "labgrafana"))

    g.call("GET", "/api/org")  # 로그인 확인
    setup_datasource(g)
    print("데이터 소스 등록: prometheus")
    setup_folder(g)
    print(f"대시보드 등록: {g.base}/d/{setup_dashboard(g)}")

    webhook = (os.getenv("DISCORD_WEBHOOK_URL") or getpass.getpass("Discord Webhook URL (화면에 표시되지 않음, 건너뛰려면 Enter): ")).strip()
    if not webhook:
        print("알림 등록은 건너뜀")
        return
    check_webhook(webhook)
    setup_alert(g, webhook)
    print(f"알림 등록: {RULE['title']} → {RECEIVER}")
    print("새 주소가 알림 전송에 반영되기까지 1분쯤 걸립니다. 부하 실험은 그 뒤에 시작하세요.")
    print("Grafana 의 Contact points 에서 Test 를 눌러 Discord 수신을 확인하세요.")


if __name__ == "__main__":
    main()
