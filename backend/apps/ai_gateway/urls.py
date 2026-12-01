from django.urls import path
from .views import (
    EmbeddingAPIView,
    SimilarityAPIView,
    ReviewAnalyzeAPIView,
)

urlpatterns = [
    # [노트와 다름] 14단계 테스트용 경로 유지
    path("embed/", EmbeddingAPIView.as_view(), name="ai-embed"),
    path("similarity/", SimilarityAPIView.as_view(), name="ai-similarity"),
    path("reviews/<int:review_id>/analyze/", ReviewAnalyzeAPIView.as_view(), name="ai-review-analyze"),
]
