# HANDOFF - product-review-service

다른 AI·다른 세션이 이어서 작업할 때 먼저 읽는 문서입니다. 작업을 마치면 1장(지금 상태)과 6장(작업 기록)을 갱신합니다.

- 수업 노트: Obsidian 볼트 `backEnd_2/01 Django & FastAPI 기반 서비스 구축/` (원본: 카톡 `DRF+FastAPI+운영배포`, 11/19)
- 노트 번호 = 이 레포의 `Step N` 커밋

## 1. 지금 상태

| 단계 | 내용 | 상태 |
|---|---|---|
| 1~3 | 기본 구축, CRUD 뼈대, 모델 | 완료 (11/20~23) |
| 4 | DRF API (Serializer + ViewSet) | 완료 (12/01) |
| 5 | 상품 목록 페이지네이션 | 완료 |
| 6 | 이미지 업로드 (Product.image, ReviewImage) | 완료 |
| 7~8 | JWT 인증, 회원가입·로그인 | 완료 |
| 9 | 템플릿 + static JS/CSS (페이지와 API URL 분리) | 완료 |
| 10 | 좋아요·북마크·댓글·신고 | 완료 |
| 11 | SQLite → PostgreSQL (Docker) | 완료 |
| 12~ | 크롤링, FastAPI AI 서버, Celery·Redis, Docker, WebSocket … | 아직 |

## 2. 매번 입력하는 명령어

```bash
cd ~/ai_vision/product-review-service
docker compose up -d                 # PostgreSQL (11단계부터 필수, Docker Desktop 켜져 있어야 함)
cd backend
source .venv/bin/activate
python manage.py runserver           # 8000이 다른 프로젝트 컨테이너에 잡혀 있으면: runserver 8010
```

| 주소 | 내용 |
|---|---|
| `/products/` | 상품 목록 페이지 (`/products/api/` 는 API) |
| `/accounts/login/`, `/accounts/signup/` | 로그인·회원가입 페이지 (`/accounts/api/...` 는 API) |
| `/reviews/`, `/interactions/like/<id>/` … | 리뷰·인터랙션 API |
| `/admin/` | 관리자 (`python manage.py createsuperuser` 로 계정 생성) |

## 3. 수업 노트와 다르게 한 것

| 항목 | 노트 | 여기 | 이유 |
|---|---|---|---|
| 위치 | `~/product-review-service` | `~/ai_vision/product-review-service` | 개인 폴더 규칙 |
| GitHub | 별도 레포 | `vision-ai-lab/product_review_service` (subtree) | 포트폴리오 모음 레포 규칙. 원본 레포에 커밋 내역이 그대로 있어 나중에 분리 가능 |
| PostgreSQL 포트 | 5433 | **5434** | 5433은 다른 프로젝트(`sentiment-postgres`)가 사용 중 |
| `.env` 위치 | 트리 그림은 루트 | `backend/.env` | settings 코드가 `BASE_DIR / ".env"` (BASE_DIR=backend) 를 읽음. `.env.example` 추가 |
| 5단계 views | `list()`만 있는 코드 | 기존 CRUD 유지 + 페이지네이션 클래스만 교체 | 노트 코드 그대로면 retrieve/create 등이 사라짐 |
| 6단계 `mysite/urls.py` | products·reviews 2개만 | 기존 accounts·interactions·ai 유지 | 노트는 일부만 보여준 것 |
| 노트 경로 오타 | `apps/product/...` | `apps/products/...` | |
| 7단계 REST_FRAMEWORK | 인증 설정만 | 인증 + 5단계 페이지네이션 설정 합침 | 덮어쓰면 리뷰 목록 페이지네이션이 사라짐 |
| 10단계 신고 | 중복 신고 시 500 (unique 제약) | 400 "이미 신고한 리뷰입니다." | 버그 수정 |
| pre-commit | `.pre-commit-config.yaml` | 파일만 있고 `pre-commit install` 안 함 | 수업에서 yaml은 건너뜀 |
| 노트 코드 | NBSP(줄바꿈 없는 공백) 섞임 | 일반 공백으로 바꿔서 붙임 | 그대로 붙이면 SyntaxError |

참고
- 6단계 이후 리뷰 쓰기는 로그인 필요. multipart로 보낼 때 `is_public`을 빼면 false로 저장됨(DRF form 동작). 9단계부터 생성 시 `is_public=True` 강제.
- 11단계 이전 SQLite 데이터는 `backups/`(Git 제외)에 `db.sqlite3.backup`, `data.json`으로 보관.

## 4. 버전

Python 3.12.15 (uv, `backend/.venv`), Django 6.1.3, DRF 3.18.3, simplejwt 5.5.1, PostgreSQL 16 (Docker), psycopg2-binary 2.9.13, django-environ 0.14.0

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
