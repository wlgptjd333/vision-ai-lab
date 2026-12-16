from prometheus_client import Histogram

# M05. 추가 지연시간(ai_delay)·실제 AI 처리시간(ai_pipeline)
STAGE = Histogram(
    "lab_stage_duration_seconds",
    "AI stage duration",
    ["stage"],
    buckets=(.005, .01, .05, .1, .25, .5, 1, 2, 5, 10, 30, 60),
)
for stage in ("ai_delay", "ai_pipeline"):
    STAGE.labels(stage)
