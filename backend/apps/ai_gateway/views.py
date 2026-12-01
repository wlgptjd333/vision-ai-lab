# [14단계 import 유지]
# [14단계 import 유지]
# [14단계 import 유지]
from requests import RequestException

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import EmbeddingRequestSerializer, SimilarityRequestSerializer
from .services import FastAPIClient

from rest_framework.permissions import AllowAny  # [노트와 다름] 15단계 노트 코드에 import 누락

# [노트 코드]
# [유지] 필요한 import
from requests import RequestException

from django.shortcuts import get_object_or_404   
# [추가] review_id로 기준 리뷰 1개를 안전하게 조회하기 위해 추가

from apps.reviews.models import Review          
# [추가] DB에서 리뷰를 조회하기 위해 추가

from .services import FastAPIClient              
# [유지] FastAPI 호출용 서비스 그대로 사용

# [노트 코드]
# ==============================
# [유지] 필요한 import
# ==============================
from requests import RequestException

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from django.shortcuts import get_object_or_404

from apps.reviews.models import Review
from .services import FastAPIClient

# [노트 코드]
# [유지] 필요한 import
from requests import RequestException

# [유지] DRF import
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

# [유지] Django import
from django.shortcuts import get_object_or_404

# [유지] 앱 import
from apps.reviews.models import Review
from .services import FastAPIClient

# [추가] AI 추론 결과 저장 모델 import
from .models import ReviewSimilarityResult


# ============================
# [추가] 유사도 점수 → 사용자용 문구 변환 함수
# ============================
def get_similarity_label(score: float) -> str:
    if score > 0.7:
        return "매우 비슷"
    if score > 0.5:
        return "비슷"
    if score > 0.3:
        return "약간 비슷"
    return "관련 있음"


class ReviewAnalyzeAPIView(APIView):
    """
    [수정]
    특정 리뷰를 기준으로 같은 상품의 다른 리뷰들과 유사도 비교
    GET /ai/reviews/<review_id>/analyze/

    변경점:
    - 유사도 기준값(threshold) 적용
    - 결과를 DB에 저장
    """
    permission_classes = [AllowAny]

    # [추가] 너무 낮은 점수는 화면에 보여주지 않기 위한 기준값
    SIMILARITY_THRESHOLD = 0.45

    # [추가] 현재 사용 중인 모델 이름 저장용 상수
    MODEL_NAME = "upskyy/e5-small-korean"

    def get(self, request, review_id):
        # [유지] 기준이 되는 리뷰 조회
        source_review = get_object_or_404(
            Review.objects.select_related("user", "product"),
            id=review_id,
            is_public=True,
        )

        # [유지] 같은 상품의 다른 리뷰 후보 조회
        candidate_reviews = (
            Review.objects
            .select_related("user")
            .filter(
                product=source_review.product,
                is_public=True
            )
            .exclude(id=source_review.id)
            .order_by("-created_at")[:20]
        )

        # [유지] 기준 리뷰 내용이 비어 있으면 에러 반환
        if not source_review.content.strip():
            return Response(
                {"detail": "분석할 리뷰 내용이 없습니다."},
                status=status.HTTP_400_BAD_REQUEST
            )

        results = []

        try:
            for candidate in candidate_reviews:
                # [유지] 후보 리뷰 내용이 비어 있으면 건너뜀
                if not candidate.content.strip():
                    continue

                similarity_result = FastAPIClient.get_similarity(
                    source_review.content,
                    candidate.content
                )

                score = round(similarity_result["similarity"], 4)

                # [추가] 기준 점수 이상인 경우만 결과에 포함
                if score >= self.SIMILARITY_THRESHOLD:
                    similarity_label = get_similarity_label(score)

                    # ============================
                    # [추가] DB 저장 또는 갱신
                    # ============================
                    saved_result, _ = ReviewSimilarityResult.objects.update_or_create(
                        source_review=source_review,
                        compared_review=candidate,
                        model_name=self.MODEL_NAME,
                        defaults={
                            "product": source_review.product,
                            "requested_by": request.user if request.user.is_authenticated else None,
                            "similarity_score": score,
                            "similarity_label": similarity_label,
                            "similarity_threshold": self.SIMILARITY_THRESHOLD,
                            "source_review_snapshot": source_review.content,
                            "compared_review_snapshot": candidate.content,
                            "compared_username_snapshot": candidate.user.username,
                        }
                    )

                    results.append({
                        # [유지] 프론트에 넘길 필드
                        "analysis_id": saved_result.id,  # [추가] 저장된 AI 결과 id
                        "review_id": candidate.id,
                        "username": candidate.user.username,
                        "content": candidate.content,
                        "score": score,
                        "label": similarity_label,  # [추가] 프론트에서 바로 사용 가능
                        "created_at": candidate.created_at.strftime("%Y-%m-%d %H:%M"),
                    })

        except RequestException as e:
            return Response(
                {"detail": f"FastAPI 호출 실패: {str(e)}"},
                status=status.HTTP_502_BAD_GATEWAY
            )

        # [유지] 점수 높은 순 정렬
        results.sort(key=lambda x: x["score"], reverse=True)

        # [유지] 상위 3개만 반환
        top_results = results[:3]

        return Response(
            {
                # [유지] 기준 리뷰 정보
                "source_review": {
                    "review_id": source_review.id,
                    "username": source_review.user.username,
                    "content": source_review.content,
                },

                # [유지] 최종 유사 리뷰 목록
                "similar_reviews": top_results,

                # [추가] 프론트에서 안내 문구에 활용할 비교 대상 수
                "candidate_count": candidate_reviews.count(),

                # [추가] 프론트/디버깅용 기준 점수
                "similarity_threshold": self.SIMILARITY_THRESHOLD,

                # [추가] 현재 사용 모델 정보
                "model_name": self.MODEL_NAME,
            },
            status=status.HTTP_200_OK
        )


# [노트와 다름] 14단계 테스트용 API(embed/similarity) 유지
class EmbeddingAPIView(APIView):
    def post(self, request):
        serializer = EmbeddingRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        texts = serializer.validated_data["texts"]

        try:
            # 현재 구조 유지: 한 문장씩 보내서 리스트로 반환
            embeddings = [FastAPIClient.get_embedding(text) for text in texts]
            return Response({"embeddings": embeddings}, status=status.HTTP_200_OK)
        except RequestException as e:
            return Response(
                {"detail": f"FastAPI 호출 실패: {str(e)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )


class SimilarityAPIView(APIView):
    def post(self, request):
        serializer = SimilarityRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        text1 = serializer.validated_data["text1"]
        text2 = serializer.validated_data["text2"]

        try:
            result = FastAPIClient.get_similarity(text1, text2)
            return Response(result, status=status.HTTP_200_OK)
        except RequestException as e:
            return Response(
                {"detail": f"FastAPI 호출 실패: {str(e)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )
