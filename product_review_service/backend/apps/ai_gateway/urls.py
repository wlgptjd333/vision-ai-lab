from django.urls import path
from .views import (
    EmbeddingAPIView,
    SimilarityAPIView,
    ReviewAnalyzeAPIView,
    ReviewAnalyzeTaskStatusAPIView,  # [18단계 추가]
)

urlpatterns = [
    # [14단계] 테스트용
    path("embed/", EmbeddingAPIView.as_view(), name="ai-embed"),
    path("similarity/", SimilarityAPIView.as_view(), name="ai-similarity"),
    # [15~17단계 유지] 분석 요청 (18단계부터 POST → Celery 작업 등록)
    path("reviews/<int:review_id>/analyze/", ReviewAnalyzeAPIView.as_view(), name="ai-review-analyze"),
    # [18단계 추가] 작업 상태 조회
    path("tasks/<str:task_id>/status/", ReviewAnalyzeTaskStatusAPIView.as_view(), name="ai-task-status"),
]
