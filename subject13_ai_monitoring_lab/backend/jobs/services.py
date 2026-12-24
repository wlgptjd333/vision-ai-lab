"""Celery Worker → FastAPI HTTP 요청. 모델은 여기서 로드하지 않는다."""
import logging
import time

import requests
from django.conf import settings

log = logging.getLogger(__name__)


def predict(job):
    """AI 서버에 연결되지 않으면 AI_RETRY_SECONDS 동안 다시 시도한다.

    기다리는 동안 Worker가 다음 작업을 꺼내지 않으므로 큐의 작업도 함께 보존된다.
    연결 실패만 다시 시도한다. AI가 돌려준 오류(4xx·5xx)와 응답 시간 초과는 바로 실패로 처리한다.
    """
    deadline = time.monotonic() + settings.AI_RETRY_SECONDS
    while True:
        try:
            response = requests.post(f"{settings.AI_SERVICE_URL}/predict", json={
                "job_id": str(job.id), "sample": job.sample, "delay_ms": job.delay_ms,
                "force_error": job.force_error,
            }, timeout=(3, settings.AI_TIMEOUT_SECONDS))
            break
        except requests.ConnectionError as exc:
            if time.monotonic() + settings.AI_RETRY_INTERVAL > deadline:
                raise
            log.warning("job_retry job_id=%s reason=%s", job.id, type(exc).__name__)
            time.sleep(settings.AI_RETRY_INTERVAL)
    response.raise_for_status()
    return response.json()
