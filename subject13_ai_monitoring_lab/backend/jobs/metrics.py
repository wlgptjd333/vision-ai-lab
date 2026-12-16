from django.http import HttpResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# M01. 검사 접수 건수
HTTP_COUNT = Counter("lab_http_requests_total", "Accepted HTTP requests", ["route", "method", "status"])

# M02. Worker 작업 완료 건수 (outcome: success / failure)
FINISHED = Counter("lab_worker_jobs_finished_total", "Saved terminal jobs", ["outcome"])

# M04, M06. 작업 대기시간·전체 완료시간 (stage: queue_wait / end_to_end)
STAGE = Histogram(
    "lab_stage_duration_seconds",
    "Pipeline stage duration",
    ["stage"],
    buckets=(.005, .01, .05, .1, .25, .5, 1, 2, 5, 10, 30, 60, 120, 300, 600),
)


class HttpMetricsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.path_info == "/api/jobs/" and request.method == "POST" and response.status_code == 202:
            HTTP_COUNT.labels("/api/jobs/", "POST", "202").inc()
        return response


def metrics_view(request):
    HTTP_COUNT.labels("/api/jobs/", "POST", "202")
    return HttpResponse(generate_latest(), content_type=CONTENT_TYPE_LATEST)
