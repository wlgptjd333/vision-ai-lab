import os
from celery import Celery
from celery.signals import worker_ready
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


@worker_ready.connect
def expose_worker_metrics(**kwargs):
    # 여러 Worker 프로세스의 측정값을 합쳐 9101 포트로 제공
    if not os.getenv("PROMETHEUS_MULTIPROC_DIR"):
        return
    from prometheus_client import CollectorRegistry, multiprocess, start_http_server
    from jobs.metrics import FINISHED, STAGE
    for outcome in ("success", "failure"):
        FINISHED.labels(outcome)
    for stage in ("queue_wait", "end_to_end"):
        STAGE.labels(stage)
    registry = CollectorRegistry()
    multiprocess.MultiProcessCollector(registry)
    start_http_server(9101, addr="0.0.0.0", registry=registry)
