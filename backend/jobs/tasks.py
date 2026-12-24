import logging
from celery import shared_task
from django.db.models import F, Q
from django.utils import timezone
from .models import InferenceJob
from .services import predict
from .metrics import FINISHED, STAGE

log = logging.getLogger(__name__)

# 작업 때문에 Worker 가 계속 죽는 경우 무한히 반복하지 않도록 막는다.
MAX_ATTEMPTS = 3


def claim(job_id, redelivered):
    """처리할 권한을 얻으면 job, 아니면 None. 조건부 UPDATE 로 중복 실행을 막는다."""
    available = Q(status="PENDING")
    if redelivered:
        # 앞선 Worker 가 끝내지 못해 다시 전달된 작업은 RUNNING 이어도 이어받는다.
        available |= Q(status="RUNNING")
    jobs = InferenceJob.objects.filter(available, pk=job_id)
    if jobs.filter(attempts__lt=MAX_ATTEMPTS).update(status="RUNNING", started_at=timezone.now(), attempts=F("attempts") + 1):
        return InferenceJob.objects.get(pk=job_id)
    if jobs.update(status="FAILURE", error=f"Worker가 {MAX_ATTEMPTS}번 중단되어 처리를 멈춤", finished_at=timezone.now()):
        log.error("job_abandoned job_id=%s", job_id)
        record_finished(InferenceJob.objects.get(pk=job_id), "failure")
    return None


def finish(job, **result):
    """결과 저장. 그사이 다른 Worker 가 이어받았으면 저장하지 않는다."""
    return InferenceJob.objects.filter(pk=job.pk, status="RUNNING", attempts=job.attempts).update(finished_at=timezone.now(), **result)


def record_finished(job, outcome):
    # M02. 성공·실패 건수, M06. 생성부터 결과 저장까지 걸린 시간
    FINISHED.labels(outcome).inc()
    elapsed = (timezone.now() - job.created_at).total_seconds()
    STAGE.labels("end_to_end").observe(max(0.0, elapsed))


@shared_task(name="jobs.run_inference", bind=True)
def run_inference(self, job_id):
    job = claim(job_id, (self.request.delivery_info or {}).get("redelivered", False))
    if job is None:
        return
    if job.attempts == 1:
        # M04. 작업 대기시간. 이어받은 작업은 중단된 시간이 섞이므로 재지 않는다.
        wait_seconds = (job.started_at - job.created_at).total_seconds()
        STAGE.labels("queue_wait").observe(max(0.0, wait_seconds))
    log.info("job_start job_id=%s attempt=%s", job_id, job.attempts)
    try:
        result = predict(job)
        saved = finish(job, status="SUCCESS", label=result["label"], confidence=result["confidence"], inference_ms=result["inference_ms"], ai_total_ms=result["ai_total_ms"])
    except Exception as exc:
        if finish(job, status="FAILURE", error=str(exc)[:500]):
            record_finished(job, "failure")
        log.exception("job_failure job_id=%s", job_id)
        raise  # Celery 로그에서도 FAILURE로 보임
    if saved:
        record_finished(job, "success")
        log.info("job_success job_id=%s", job_id)
