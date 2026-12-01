# product-review-service

상품 리뷰 서비스 실습 — **Django + DRF 서비스 서버(backend)** 와 **FastAPI AI 서버(ai-server)** 를 나눠서 만든다.

```
Users → Clients → Backend Server (Django·DRF) ─┬→ Static File (static/·media/)
Admin → Clients → Admin Server (Django Admin)   ├→ Database (SQLite → PostgreSQL)
ML    → Clients → ML Server (FastAPI)  ←── ai_gateway가 HTTP로 호출
```

**왜 나누나:** AI 모델은 무겁고 웹 서버와 바뀌는 주기가 다르다. 한 프로세스에 넣으면 모델 로딩이 웹 응답을 막고 패키지 버전도 꼬인다. 그래서 서버마다 폴더와 `.venv`를 따로 둔다.

## 폴더

| 폴더 | 내용 |
|---|---|
| `backend/` | Django 프로젝트 `mysite` + 앱 (`apps/accounts`·`products`·`reviews`·`interactions`·`ai_gateway`·`crawling`, 공통 `core`) |
| `ai-server/` | FastAPI AI 서버 (임베딩·유사도, WebSocket) |
| `docker-compose.yml` | db·redis·web·fastapi·celery 전체 (web 8010, fastapi 8002) |

## 진행

| 단계 | 내용 | 상태 |
|---|---|---|
| 1~3 | 기본 구축, CRUD 뼈대, 모델 | ✅ |
| 4~8 | DRF API, 페이지네이션, 이미지 업로드, JWT, 회원가입·로그인 | ✅ |
| 9~10 | 템플릿·JS 화면, 좋아요·북마크·댓글·신고 | ✅ |
| 11 | PostgreSQL 전환 (Docker) | ✅ |
| 12 | 크롤링 (화해·글로우픽·다나와, Selenium) | ✅ |
| 13~17 | FastAPI AI 서버, 리뷰 유사도 분석·저장 | ✅ |
| 18~21 | Celery·Redis 비동기, Docker Compose, WebSocket, logging | ✅ |
| 23~24 | pgvector 유사도 검색, Soft Delete·크롤링 윤리 | ✅ |
| 25~30 | CI · 배포 · 모니터링 · K8s | 진행 예정 |

진도·명령어·노트와 다른 점은 [HANDOFF.md](HANDOFF.md)에 있습니다.

## 실행 (WSL Ubuntu)

```bash
cd backend
docker compose -f ../docker-compose.yml up -d   # PostgreSQL (11단계부터)
cp .env.example .env                            # 처음 한 번, 비밀번호 수정
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

- Python 3.12, Django 6.1, DRF 3.18
- 앱을 `apps/` 아래 두었기 때문에 각 `apps.py`의 `name`은 `"apps.<앱이름>"`이고 `INSTALLED_APPS`도 같은 경로로 등록한다.
- `AUTH_USER_MODEL = "accounts.User"` 는 첫 migrate 전에 정해야 한다 (나중에 바꾸면 DB를 다시 만들어야 함).
- `media/`, `.env`, `.venv`, `backups/` 는 올리지 않는다.
