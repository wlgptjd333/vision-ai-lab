from django.conf import settings
from django.http import HttpResponse
from prometheus_client import CollectorRegistry, Gauge, generate_latest, CONTENT_TYPE_LATEST
from redis import Redis


def pipeline_metrics(request):
    # M03. Redis 기본 큐에 대기 중인 메시지 수
    registry = CollectorRegistry()
    depth = Gauge("lab_redis_queue_depth", "Ready messages in default queue", registry=registry)
    try:
        with Redis.from_url(settings.CELERY_BROKER_URL, socket_connect_timeout=2, socket_timeout=2) as client:
            queue_name = getattr(settings, "CELERY_TASK_DEFAULT_QUEUE", "celery")
            depth.set(client.llen(queue_name))
    except Exception:
        return HttpResponse("Redis queue query failed", status=503)
    return HttpResponse(generate_latest(registry), content_type=CONTENT_TYPE_LATEST)
