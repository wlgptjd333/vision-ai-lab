from django.urls import path
from .views import (
    EmbeddingAPIView,     # [유지] 기존 사용 중이면 유지
    SimilarityAPIView,    # [유지] 기존 사용 중이면 유지
    ReviewAnalyzeAPIView, # [유지] 분석 API
)

urlpatterns = [
    # [노트와 다름] 14단계 테스트용 경로 유지
    path("embed/", EmbeddingAPIView.as_view(), name="ai-embed"),
    path("similarity/", SimilarityAPIView.as_view(), name="ai-similarity"),
    # [유지] 기존 URL
    path("reviews/<int:review_id>/analyze/", ReviewAnalyzeAPIView.as_view(), name="ai-review-analyze"),
]
