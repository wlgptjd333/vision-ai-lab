"""FastAPI 단독 실행 검사: /health 대기 → /predict 실제 추론 → 결과 확인.

사용법: python3 ci/probe.py 28001
성공하면 종료 코드 0, 실패하면 1. Python 표준 라이브러리만 사용한다.
"""
import argparse
import json
import sys
import time
import urllib.request

SAMPLE = "rocket"
# 모델과 샘플 사진이 고정되어 있어 결과도 항상 같다. 다르면 모델이나 전처리가 바뀐 것이다.
EXPECTED_LABEL = "space shuttle"


def request(url, payload=None, timeout=15):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    # 4xx·5xx 응답은 urlopen이 예외로 알려 준다.
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.load(res)


def wait_health(base, limit):
    """모델을 내려받고 읽을 때까지 기다린다. 준비 전에는 연결이 거절된다."""
    until = time.monotonic() + limit
    while True:
        try:
            health = request(f"{base}/health", timeout=3)
            if health.get("status") == "ok":
                return health
            reason = f"응답 {health}"
        except (OSError, ValueError) as error:
            reason = error
        if time.monotonic() >= until:
            raise RuntimeError(f"{limit}초 안에 준비되지 않음: {reason}")
        time.sleep(2)


def check_predict(base):
    result = request(f"{base}/predict", {"sample": SAMPLE})
    if result.get("label") != EXPECTED_LABEL:
        raise RuntimeError(f"예상 라벨 {EXPECTED_LABEL!r}와 다름: {result}")
    if not 0 < result.get("confidence", 0) <= 1:
        raise RuntimeError(f"confidence 범위 오류: {result}")
    if not result.get("inference_ms", 0) > 0:
        raise RuntimeError(f"추론 시간이 없음: {result}")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("port", type=int, help="FastAPI에 연결된 포트")
    p.add_argument("--wait-seconds", type=int, default=180, help="준비를 기다리는 최대 시간")
    args = p.parse_args()
    base = f"http://127.0.0.1:{args.port}"
    try:
        health = wait_health(base, args.wait_seconds)
        print(f"[1/2] /health 통과: model={health.get('model')}")
        result = check_predict(base)
        print(f"[2/2] /predict 통과: label={result['label']}, "
              f"confidence={result['confidence']:.4f}, inference_ms={result['inference_ms']}")
    except Exception as error:
        print(f"실패: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
