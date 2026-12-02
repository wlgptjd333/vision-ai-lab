import requests
from django.conf import settings


class FastAPIClient:
    # [노트와 다름] 18단계 노트의 services.py 에는 get_embedding(1개)만 있어서
    # 14단계 테스트 API(/ai/embed/, 여러 문장)가 AttributeError(500)로 깨짐 → 14단계 메서드 복원
    @staticmethod
    def get_embeddings(texts: list[str]) -> dict:
        response = requests.post(
            f"{settings.FASTAPI_BASE_URL}/api/v1/recommend/embed",
            json={"texts": texts},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_embedding(text: str):
        response = requests.post(
            f"{settings.FASTAPI_BASE_URL}/api/v1/recommend/embed",
            json={"texts": [text]},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()["embeddings"][0]

    @staticmethod
    def get_similarity(text1: str, text2: str) -> dict:
        response = requests.post(
            f"{settings.FASTAPI_BASE_URL}/api/v1/recommend/similarity",
            json={
                "text1": text1,
                "text2": text2,
            },
            timeout=20,
        )
        response.raise_for_status()
        return response.json()
