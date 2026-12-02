# HANDOFF - product-review-service

다른 AI·다른 세션이 이어서 작업할 때 먼저 읽는 문서입니다. 작업을 마치면 1장(지금 상태)과 6장(작업 기록)을 갱신합니다.

- 수업 노트: Obsidian 볼트 `backEnd_2/01 Django & FastAPI 기반 서비스 구축/` (0~24), `backEnd_2/02 Django 심화 및 배포 실습/` (25~30). 원본: 카톡 `DRF+FastAPI+운영배포` (11/19)
- 노트 번호 = 이 레포의 `Step N` 커밋

## 1. 지금 상태

| 단계 | 내용 | 상태 |
|---|---|---|
| 1~3 | 기본 구축, CRUD 뼈대, 모델 | 완료 (11/20~23) |
| 4~8 | DRF API, 페이지네이션, 이미지 업로드, JWT, 회원가입·로그인 | 완료 (12/01) |
| 9~10 | 템플릿 + static JS/CSS, 좋아요·북마크·댓글·신고 | 완료 |
| 11 | SQLite → PostgreSQL (Docker) | 완료 |
| 12 | 크롤링 앱 (화해·글로우픽·다나와 수집, Selenium 리뷰 수집) | 완료 (사이트 제약은 3장) |
| 13~14 | FastAPI AI 서버 (e5-small-korean 임베딩), Django → FastAPI 연결 | 완료 |
| 15~17 | 리뷰 유사도 분석 API + 상세 화면 버튼, UI 개편, 결과 DB 저장 | 완료 |
| 18 | Celery + Redis 비동기 분석 (task_id, 상태 polling) | 완료 |
| 19 | 전체 Docker Compose (db·redis·web·fastapi·celery) | 완료 |
| 20 | WebSocket 실시간 결과 (Celery → Redis Pub/Sub → FastAPI → 브라우저) | 완료 |
| 21 | logging | 완료 |
| 22 | 고도화 계획 (문서만, 코드 없음) | 해당 없음 |
| 23 | pgvector (ReviewEmbedding + ivfflat 인덱스, DB에서 코사인 검색) | 완료 |
| 24 | Soft Delete (리뷰) + 크롤링 윤리 (robots.txt, 재시도, 랜덤 지연) | 완료 |
| 25~30 | CI, AWS 배포, 모니터링, K8s, 기술문서 (02 폴더) | 아직 |

## 2. 매번 입력하는 명령어

19단계부터는 Docker로 전부 띄우는 것이 기본입니다 (Docker Desktop 켜져 있어야 함).

```bash
cd ~/ai_vision/product-review-service
docker compose up -d                 # db, redis, web, fastapi, celery
docker compose logs -f celery        # 분석 작업 로그 보기
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

| 주소 | 내용 |
|---|---|
| http://127.0.0.1:8010/products/ | 상품 목록·상세 페이지 (상세에서 AI 분석 버튼) |
| http://127.0.0.1:8010/accounts/login/ | 로그인 (`/accounts/api/...` 는 API) |
| http://127.0.0.1:8010/admin/ | 관리자 (삭제된 리뷰도 보이고 복구·완전삭제 액션 있음) |
| http://127.0.0.1:8002/docs | FastAPI AI 서버 |

Docker 없이 로컬로 돌릴 때 (db·redis 컨테이너만 띄우고 터미널 3개):

| 터미널 | 명령어 |
|---|---|
| 1 Django | `cd backend && source .venv/bin/activate && python manage.py runserver 8010` |
| 2 Celery | `cd backend && source .venv/bin/activate && celery -A mysite worker --loglevel=info --pool=solo` |
| 3 FastAPI | `cd ai-server && source .venv/bin/activate && REDIS_URL=redis://127.0.0.1:6381/0 uvicorn main:app --reload --port 8002` |

주의: 로컬 celery와 컨테이너 celery를 동시에 켜두면 같은 Redis를 보고 있어서 작업을 나눠 가져감. 한쪽만 켤 것.

크롤링 명령어 (backend에서):

```bash
python manage.py test_crawl                 # 검색 페이지 → 상품 target 생성
python manage.py test_review_crawl          # 상품 페이지 리뷰 수집 (Selenium, 크롬 필요)
python manage.py scheduled_crawl --limit 3  # 스케줄용 (cron 등록은 안 함)
```

## 3. 수업 노트와 다르게 한 것

| 항목 | 노트 | 여기 | 이유 |
|---|---|---|---|
| 위치 | `~/product-review-service` | `~/ai_vision/product-review-service` | 개인 폴더 규칙 |
| GitHub | 별도 레포 | `vision-ai-lab/product_review_service` (subtree) | 포트폴리오 모음 레포 규칙. 원본 레포에 커밋 내역이 그대로 있어 나중에 분리 가능 |
| 포트 | db 5433, redis 6379, web 8000, fastapi 8001 | **db 5434, redis 6381, web 8010, fastapi 8002** | 다른 프로젝트 컨테이너(store-anomaly 8000·8001, sentiment 5433·6380, kh-subject9 redis 6379)가 사용 중 |
| `docker-compose.yml` 위치 | `backend/` | 레포 루트 | web·fastapi 두 폴더를 build 하므로 루트가 자연스러움 |
| db 이미지 | `postgres:16` → 23단계 `pgvector/pgvector:pg16` | 같음. 단 이미지 교체 후 collation 경고 → `REINDEX DATABASE` + `ALTER DATABASE ... REFRESH COLLATION VERSION` (product_db, postgres, template1) | 이미지의 glibc 버전이 달라서 |
| `.env` 위치 | 트리 그림은 루트 | `backend/.env` | settings가 `BASE_DIR / ".env"` 를 읽음. `.env.example` 추가 |
| 노트 일부 코드 | 바뀐 부분만 보여주는 코드가 많음 | 기존 코드와 합침 | 덮어쓰면 앞 단계 기능이 사라짐. 아래 목록 |
| └ 5단계 views | `list()`만 | CRUD 유지 + 페이지네이션 클래스만 교체 | |
| └ 6·15·17·18단계 urls | 일부 경로만 | 기존 경로 유지 | |
| └ 7단계 REST_FRAMEWORK | 인증 설정만 | 인증 + 페이지네이션 합침 | |
| └ 12단계 crawl_service / save_service | 마지막 코드는 검색 크롤링 함수만 | 리뷰 크롤링 함수(`crawl_product_review_target`, `save_review_result`)도 유지 | test_review_crawl·scheduled_crawl이 사용 |
| └ 15단계 ai_gateway views | 14단계 embed/similarity API 없음 | 유지 | 테스트용으로 계속 씀 |
| └ 18단계 product-detail.js | 일부만 있는 짧은 버전 | 17단계 전체 파일 + 18단계 polling + 20단계 WebSocket 합침 | 그대로면 리뷰 작성·수정·삭제 화면이 사라짐 |
| └ 24단계 crawl_service / scheduled_crawl | 초기 버전(검색 페이지 파싱만)으로 되돌린 코드 | 기존 collector 구조 유지, `http.py`(robots·재시도·지연)만 노트대로 교체 | 모든 collector가 `fetch_page`를 쓰므로 윤리 규칙이 자동 적용됨 |
| 24단계 Review.rating | 검증 없음 | 1~5 검증(MinValueValidator/MaxValueValidator) 유지 | 노트대로면 평점 9도 저장됨 |
| 노트 경로 오타 | `apps/product/...` | `apps/products/...` | |
| 10단계 신고 | 중복 신고 시 500 | 400 "이미 신고한 리뷰입니다." | 버그 수정 |
| 12단계 다나와 | 크롤링 | 수집 안 됨 (Akamai Access Denied) | 차단 우회는 하지 않음 |
| 12단계 글로우픽 | 검색 결과 수집 | 0건 (JS 렌더링 페이지라 requests로 안 보임) | |
| 12단계 화해 리뷰 | 리뷰 본문 | 수집은 되지만 본문 대신 작성자 정보가 잡힘 | 사이트 구조가 바뀌어 셀렉터가 안 맞는 듯 |
| 12단계 크롬 | `version_main=145` | `version_main=None` (WSL에 Chrome 158 설치) | 설치된 버전에 맞춤 |
| 12단계 cron | crontab 등록 | 등록 안 함 | 실제 사이트에 주기적으로 요청이 가므로 |
| 19단계 Selenium import | 파일 위에서 import | 함수 안에서 import | 크롬 없는 컨테이너에서도 서버가 뜨게 |
| 19단계 ai-server 이미지 | requirements 그대로 | CPU용 torch 먼저 설치 후 나머지 설치 | CUDA torch는 이미지가 수 GB |
| 18단계 services.py | `get_embedding`(1개)만 있는 버전 | 14단계 `get_embeddings`(여러 개)도 유지 | 노트대로면 `/ai/embed/`가 AttributeError로 500 (12/02 발견·수정) |
| 21단계 FastAPI logging | `logging.getLogger`만 | `main` logger에 INFO 핸들러 추가 (`[ws]` 접두어) | 레벨 설정이 없어 `[WS CONNECT]` 등 INFO 로그가 하나도 안 보였음 (12/02 발견·수정) |
| 18·23단계 Redis 주소 | `redis://redis:6379` 고정 | `settings.REDIS_URL` (env) | 로컬·컨테이너 둘 다 동작 |
| pre-commit | `.pre-commit-config.yaml` | 파일만 있고 `pre-commit install` 안 함 | 수업에서 yaml은 건너뜀 |
| 노트 코드 | NBSP(줄바꿈 없는 공백) 섞임 | 일반 공백으로 바꿔서 붙임 | 그대로 붙이면 SyntaxError |

참고
- 6단계 이후 리뷰 쓰기는 로그인 필요. 9단계부터 생성 시 `is_public=True` 강제.
- 11단계 이전 SQLite 데이터는 `backups/`(Git 제외)에 보관.
- 컨테이너는 `restart: always` 라서 Docker Desktop을 켜면 자동으로 올라옴. 안 쓸 때는 `docker compose stop`.
- 24단계 이후 리뷰 DELETE는 실제 삭제가 아니라 `is_deleted=True`. `Review.objects`는 삭제 안 된 것만, `Review.all_objects`는 전부.

## 4. 버전

| 구분 | 버전 |
|---|---|
| backend | Python 3.12.15 (uv, `backend/.venv`), Django 6.1.3, DRF 3.18.3, simplejwt 5.5.1, django-environ 0.14.0, psycopg2-binary 2.9.13, celery 5.7.0, redis 8.1.0, pgvector 0.5.1, selenium 4.54.0, beautifulsoup4 4.15.0 |
| ai-server | fastapi 0.165.0, uvicorn 0.55.0, sentence-transformers 6.3.0 (`upskyy/e5-small-korean`, 384차원), torch 2.15.0 (컨테이너는 CPU), redis 8.2.0, websockets 17.4 |
| 인프라 | PostgreSQL 16 + pgvector 0.8 (`pgvector/pgvector:pg16`), Redis 7, Chrome 158 (WSL, Selenium용) |

## 5. Git / GitHub

```bash
cd ~/ai_vision/product-review-service && git add -A && git commit -m "Step N: ..."
cd ~/vision-ai-lab && git pull --ff-only
git subtree pull --prefix=product_review_service ~/ai_vision/product-review-service main -m "Merge product_review_service: ..."
git push origin main
```

## 6. 작업 기록

| 날짜 | 내용 |
|---|---|
| 11/20 | 1단계 (기본 구축) |
| 11/23 | 2~3단계 (CRUD 뼈대, 모델) |
| 12/01 | 4~11단계. 단계마다 노트 코드 적용 후 curl로 확인하고 커밋. HANDOFF 작성 |
| 12/01 | 12~24단계. 크롤링(실제 사이트), FastAPI, Celery, Docker, WebSocket, logging, pgvector, Soft Delete. 각 단계 실제 실행해서 확인 후 커밋 (유사도 0.36/0.23, Celery SUCCESS, WebSocket 수신, ReviewEmbedding 384차원 저장, soft delete 후 404·복구 확인) |
| 12/02 | 11~24단계 전체 재점검 (docker compose). 2건 수정: 14단계 `/ai/embed/` 500(18단계에서 `get_embeddings` 사라짐), 21단계 FastAPI INFO 로그 미출력. 나머지(PostgreSQL, 크롤링 데이터, FastAPI, 분석·Celery·WebSocket, 결과 저장, pgvector ivfflat, Soft Delete) 정상 |
