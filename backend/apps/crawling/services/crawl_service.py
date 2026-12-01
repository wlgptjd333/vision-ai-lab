# apps/crawling/services/crawl_service.py

# [유지] 사이트별 collector import
from apps.crawling.collectors.danawa_collector import collect_danawa_search
from apps.crawling.collectors.hwahae_collector import collect_hwahae_search
from apps.crawling.collectors.glowpick_collector import collect_glowpick_search

# [유지] 저장 서비스 사용
from apps.crawling.services.save_service import save_search_result


def crawl_search_target(target) -> dict:
    """
    [유지]
    - site에 따라 collector 선택
    - 저장은 save_service에 맡기고
    - 여기서는 결과 요약만 반환
    """

    if target.site == "danawa":
        result = collect_danawa_search(target)

    elif target.site == "hwahae":
        result = collect_hwahae_search(target)

    elif target.site == "glowpick":
        result = collect_glowpick_search(target)

    else:
        raise ValueError(f"지원하지 않는 사이트입니다: {target.site}")

    save_result = save_search_result(target, result)

    return {
        "page_title": save_result["page_title"],
        "candidate_count": save_result["candidate_count"],
        "created_count": save_result["created_count"],
        "updated_count": save_result["updated_count"],
        # [추가] product target 생성 결과도 함께 반환
        "created_product_targets": save_result["created_product_targets"],
        "reactivated_product_targets": save_result["reactivated_product_targets"],
    }


# =============================================================
# [노트와 다름] 노트 마지막 수정본(4단계 보완)은 검색 크롤링 함수만 남아 있어서
# test_review_crawl / scheduled_crawl 이 쓰는 리뷰 크롤링 함수가 사라진다.
# 노트의 "(수정) 리뷰로 변경" 버전 함수를 아래에 함께 유지한다.
# =============================================================
# [19단계] 리뷰 collector(Selenium)는 함수 안에서 import → 크롬 없는 컨테이너에서도 서버가 뜸
from apps.crawling.services.save_service import save_review_result


def crawl_product_review_target(target, review_limit: int = 20) -> dict:
    """
    product target에 대해 사이트별 리뷰 collector를 실행하고 저장합니다.
    """

    if target.site == "danawa":
        from apps.crawling.collectors.danawa_review_collector import DanawaReviewCollector
        collector = DanawaReviewCollector()
    elif target.site == "hwahae":
        from apps.crawling.collectors.hwahae_review_collector import HwahaeReviewCollector
        collector = HwahaeReviewCollector()
    elif target.site == "glowpick":
        from apps.crawling.collectors.glowpick_review_collector import GlowpickReviewCollector
        collector = GlowpickReviewCollector()
    else:
        raise ValueError(f"지원하지 않는 사이트입니다: {target.site}")

    reviews = collector.collect_reviews(target.url, limit=review_limit)
    save_result = save_review_result(target, reviews)

    return {
        "review_count": save_result["review_count"],
        "created_count": save_result["created_count"],
        "updated_count": save_result["updated_count"],
    }
