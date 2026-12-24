# AI Monitoring Lab — AI 추론 파이프라인 모니터링

검사 요청이 몰리거나 AI가 느려질 때 **어디서 밀리는지 찾고, 관리자가 바로 알게 하는** 미니 플랫폼입니다. 결과가 늦게 나온다는 사실만으로는 대기열, Worker, AI 계산 중 무엇이 원인인지 알 수 없어서 구간마다 시간을 재도록 만들었습니다. 배추 검사 모델이 아니라 공개 이미지 분류 모델(MobileNetV2)을 씁니다.

## 핵심 결과

| 질문 | 측정 결과 | 근거 |
|---|---|---|
| AI가 2초 느려지면 어디가 밀리나 | AI 계산은 약 12ms 그대로, 작업 대기가 최고 26.2초·큐 24건. Worker 슬롯 2개가 묶인 것이 원인 | [10번 문서 3장](docs/10_시스템모니터링및최적화보고서.md) |
| 일부 요청이 실패하면 나머지는 | 30건 중 13건 강제 실패, 나머지는 평소와 비슷한 속도로 처리, 미완료 0건 | [10번 문서 3장](docs/10_시스템모니터링및최적화보고서.md) |
| 지연을 관리자가 알 수 있나 | 시작 12초 뒤 알림 상태로 바뀌고 Discord로 발생·해제 메시지 수신 | [10번 문서 4장](docs/10_시스템모니터링및최적화보고서.md) |
| Worker를 늘리면 대기가 줄어드나 | Kubernetes에서 Worker 1 → 2개로 평균 대기 14.16초 → 6.57초 (54% 감소) | [12번 문서 5장](docs/12_서비스배포및운영보고서.md) |
| AI 서버가 사라지면 | 6.1초 만에 새 Pod가 준비되고 다음 검사 성공 (작업이 없을 때 삭제한 결과) | [12번 문서 5장](docs/12_서비스배포및운영보고서.md) |
| 처리 중에 서버가 죽으면 | AI Pod 삭제 시 30건 중 12~18건 실패 → 자동 재시도를 넣어 0건 (전후 각 3회). Worker 즉시 종료 시 4건 미완료 → 작업 회수를 넣어 0건 (전후 각 3회) | [12번 문서 5장](docs/12_서비스배포및운영보고서.md) |
| 장애가 한꺼번에 오면 | 지연·요청 증가·오류·AI Pod 삭제를 이어서 적용. 6.7초 만에 복구, AI Pod 1 → 2 → 1개 자동 조절, 1,830건 중 의도하지 않은 실패 0건 | [12번 문서 5장](docs/12_서비스배포및운영보고서.md) |

아직 안 한 것: AWS EC2 배포, 시연 영상. CI(이미지 빌드·추론 테스트)는 GitHub Actions에서 통과했습니다.

![지연 알림이 발생한 구간의 Grafana 그래프](docs/images/monitoring/C-ALERT_grafana.png)

| 영역 | 기술 |
|---|---|
| 서비스 | Django·DRF, Celery, Redis, PostgreSQL, FastAPI |
| AI | MobileNetV2 ONNX, ONNX Runtime (CPU) |
| 모니터링 | Prometheus, Grafana, Discord 알림 |
| 실행 환경 | Docker Compose, Kubernetes(Minikube), GitHub Actions |

기본 검사 서비스는 예제 코드로 시작했고, 이 저장소에서 추가한 부분은 구간별 지표(M01~M06), Prometheus·Grafana 구성, 부하 실험과 병목 분석, Discord 알림, Kubernetes 설정과 실행 스크립트입니다.

## 실험 시나리오

30건 실험은 모두 동시 요청 4개로 보냈습니다. K8S-E2R·E4R은 전후 각 3회, 나머지는 1회 측정입니다.

| ID | 상황 | 방법 | 결과 |
|---|---|---|---|
| A | 평소 검사 1건 | 1건 | 34ms에 완료 |
| B | 검사가 연속으로 들어옴 | 30건 | 모두 성공, 대기 최고 245ms |
| C | AI가 느려짐 | 30건, 지연 2초 | 모두 성공, 큐 24건, 대기 최고 26.2초 |
| D | AI 오류가 섞임 | 30건, 오류 확률 30% | 13건 실패, 나머지는 정상 처리 |
| C-ALERT | 지연을 알려야 함 | C와 같음 | 12초 뒤 알림 상태, Discord 수신 |
| K8S-C | Kubernetes에서도 알림이 오는지 | C와 같음 | 9초 뒤 알림 상태, Discord 수신 |
| K8S-E | AI 서버가 사라짐 | AI Pod 삭제 | 6.1초 만에 복구 |
| K8S-E2 | 검사 중 AI 서버가 사라짐 | 30건 처리 중 AI Pod 삭제 | 6~7초 만에 복구, 12~18건 실패 |
| K8S-E2R | 자동 재시도를 넣고 다시 확인 | K8S-E2와 같음 | 30건 모두 성공 |
| K8S-E3 | 검사 중 Worker Pod가 사라짐 | 30건 처리 중 Worker Pod 삭제 | 6.8초 만에 복구, 30건 성공 |
| K8S-E4 | 검사 중 Worker가 갑자기 죽음 | 30건 처리 중 프로세스 즉시 종료 | 자동 재시작, 4건 미완료 |
| K8S-E4R | 작업 회수를 넣고 다시 확인 | K8S-E4와 같음 | 30건 모두 성공, 중단된 2건은 약 2분 안에 이어서 처리 |
| K8S-F | 서버 수를 직접 늘리고 줄임 | Worker·AI 1→2→1개 | 검사 4건 성공, 수집 대상 5→7→5개 |
| K8S-F1 | Worker를 늘리면 빨라지는지 | C 조건으로 1개와 2개 비교 | 평균 대기 54% 감소 |
| K8S-H | CPU 사용량이 높아짐 | 추론 동시 4개, 180초 | AI Pod 1→2→1개 자동 조절 |
| K8S-MIX | 장애가 한꺼번에 옴 | 지연 2초 → 초당 12건·오류 30% 중 AI Pod 삭제 | 6.7초 만에 복구, AI Pod 1→2→1개, 의도하지 않은 실패 0건 |

A~D와 C-ALERT는 [10번 문서](docs/10_시스템모니터링및최적화보고서.md), K8S 실험은 [12번 문서 5장](docs/12_서비스배포및운영보고서.md)에 조건과 기록이 있습니다.

## 상세 문서

| 문서 | 내용 |
|---|---|
| [07 공통개발규약](docs/07_공통개발규약.md) | 지표·실험 ID·배포 기록 규칙 |
| [10 시스템모니터링및최적화보고서](docs/10_시스템모니터링및최적화보고서.md) | 구성, 기준선, 병목, 알림 |
| [12 서비스배포및운영보고서](docs/12_서비스배포및운영보고서.md) | Docker·Kubernetes 배포, CI/CD, 실험 계획과 결과 |

모델 학습과 장비 연동은 이 프로젝트의 범위가 아니어서 08·09·11번 문서는 없습니다.

## 1. 구현 범위

- AI 추론 시작 버튼 → DRF 작업 등록(HTTP 202) → Redis → Celery Worker → FastAPI 실제 CPU 추론 → Django ORM → PostgreSQL → JS 폴링.
- 정상 추론, 인위적 지연, 인위적 503 오류, DB 결과 이력, 요청 발생기, 컨테이너 헬스체크와 job_id 공통 로그.
- Prometheus·Grafana 수집, `/metrics` 계측(M01~M06), 대시보드, Discord 알림은 이후 추가했습니다: `compose.override.yaml`, `monitoring/prometheus.yml`, `backend/jobs/metrics.py`, `ai/metrics.py`, 대시보드·알림 규칙 `monitoring/grafana/`. 실험과 결과는 [docs/10_시스템모니터링및최적화보고서.md](docs/10_시스템모니터링및최적화보고서.md).
- Kubernetes 배포 설정은 `k8s-monitoring/`에 있습니다. 실행 방법은 [10. Kubernetes 실행](#10-kubernetes-실행), 상세는 [docs/12_서비스배포및운영보고서.md](docs/12_서비스배포및운영보고서.md).
- 회원가입/JWT, 관리자 페이지, 파일 업로드, Lakehouse는 이 실습의 목적과 무관하여 제외합니다. 로컬 전용으로 인증도 생략했습니다. 외부 공개/EC2 배포용 코드가 아닙니다.

```mermaid
flowchart LR
    U[HTML / JS] -->|POST /api/jobs/| D[DRF backend :8000]
    D -->|PENDING 저장| P[(PostgreSQL)]
    D -->|작업 ID 발행| R[(Redis broker)]
    R --> W[Celery Worker]
    W -->|HTTP POST /predict| A[FastAPI ai :8001]
    A --> M[MobileNetV2 ONNX CPU]
    M --> A
    A -->|JSON| W
    W -->|Django ORM 결과 저장| P
    U -->|GET /api/jobs/ ID| D
    P -->|조회| D
    D -->|JSON| U
```

| 서비스명 | 담당 역할 | 호스트 포트 | 컨테이너 포트 |
|---|---|---|---|
| backend | Django / DRF / 웹 화면 | 8000 | 8000 |
| ai | FastAPI / 실제 모델 서빙 | 8001 | 8001 |
| worker | Celery 작업 실행 | 없음 | 없음 |
| redis | 작업 큐 (broker) | 없음 | 6379 |
| postgres | 작업 및 결과 DB | 5433 | 5432 |

Redis는 큐이며 DB 결과의 원본은 PostgreSQL입니다. Worker는 backend와 동일한 코드 및 이미지를 사용하되 다른 프로세스로 실행됩니다. FastAPI에는 DB ORM이 없습니다.

## 2. 실행 전 준비 (Windows + WSL2 Ubuntu)

1. Docker Desktop을 실행합니다. Settings → Resources → WSL Integration에서 사용하는 Ubuntu를 활성화합니다.
2. WSL 터미널에서 아래 명령이 정상 실행되는지 확인합니다.

```bash
docker version
docker compose version
```

3. ZIP을 홈 디렉토리 아래에 풀고 해당 폴더로 이동합니다. 예시:

```bash
cd ~
unzip /mnt/c/Users/윈도우사용자명/Downloads/ai_monitoring_lab.zip
cd ~/ai_monitoring_lab
```

이미 압축을 풀었다면 실제 폴더로 `cd`만 하면 됩니다. 별도 venv, GPU, CUDA, 로컬 PostgreSQL, 로컬 Redis 설치는 필요하지 않습니다. Docker 이미지 다운로드와 Hugging Face 최초 모델 다운로드에는 인터넷이 필요합니다. x86-64 PC / Python 3.12 컨테이너 기준으로 작성했습니다.

## 3. 최초 실행 — 아래 명령 그대로

```bash
cp env.sample .env
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 600
docker compose ps
```

`--wait` 옵션을 지원하지 않는 오래된 Compose 버전이면 Docker Desktop을 업데이트하거나 `docker compose up -d --build` 후 `docker compose ps`로 확인합니다. 초기 빌드 시 파이썬 라이브러리가 설치됩니다. 모델은 최초 AI 컨테이너 시작 때 Hugging Face에서 자동 다운로드되고 `hf_cache` 볼륨에 보관됩니다. Django의 `migrate`는 backend 시작 명령에 포함되어 있습니다.

브라우저에서 **http://localhost:8000/** 에 접속합니다. 5개 서비스가 모두 running/healthy인지 확인한 뒤 버튼을 누릅니다.

| 확인 대상 | 주소 |
|---|---|
| 실험 화면 | http://localhost:8000/ |
| DRF 최근 20건 JSON | http://localhost:8000/api/jobs/ |
| Django + DB + Redis 상태 | http://localhost:8000/health/ |
| FastAPI Swagger | http://localhost:8001/docs |
| FastAPI 모델 준비 상태 | http://localhost:8001/health |
| 샘플 사진 | http://localhost:8001/samples/rocket |

AI 컨테이너는 모델 다운로드·로드·warm-up 성공 후 health 200을 반환합니다. worker는 backend 및 AI가 healthy인 후 실행됩니다. backend health는 DB/Redis만 점검하며 AI 장애 시에도 웹을 이용할 수 있도록 의도적으로 분리했습니다.

## 4. 정상 작동 확인

화면에서 로켓/우주비행사 샘플을 선택하고 AI 추론 시작을 누릅니다. 실제 예측 라벨과 confidence는 모델 결과에 따라 달라집니다. SUCCESS, FAILURE는 서비스 작업 상태이지 제품 OK/NG 또는 AI 정확도가 아닙니다.

```bash
# 요청 등록 → HTTP 202 + id
curl -i -X POST http://localhost:8000/api/jobs/ \
  -H 'Content-Type: application/json' \
  -d '{"sample":"rocket"}'

# 위 응답의 id를 복사하여 조회
curl http://localhost:8000/api/jobs/실제_UUID/

# DRF → Celery → AI 로그에서 같은 job_id 찾기
# Ctrl+C는 로그 보기만 종료합니다.
docker compose logs -f backend worker ai
```

### 통합 테스트 (실제 모델 / Redis / Celery / PostgreSQL)

```bash
python3 scripts/smoke_test.py
```

정상 1건, 2초 지연 1건, 강제 오류 1건을 생성하고 실제 결과를 조회합니다. 모두 기대 상태일 때 `PASS`가 출력됩니다. 별도의 단위 테스트는 아래 명령입니다(실제 AI 호출과 Redis 발행을 mock으로 대체하여 검증).

```bash
docker compose exec backend python manage.py check
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python manage.py test jobs
```

호스트 포트를 바꿨다면 smoke test에 `--base http://localhost:새포트 --ai http://localhost:새AI포트`를 지정합니다.

## 5. 나중에 모니터링할 수 있는 상황 만들기 (요청 발생 도구만 제공)

웹 화면에 실행 유형 3종이 있습니다.

| 선택 | 실제 동작 |
|---|---|
| 정상 | 실제 MobileNetV2 추론 |
| 느린 추론 | FastAPI에서 2초 대기 후 실제 추론 |
| 강제 오류 | FastAPI에서 의도적인 503 → Worker가 DB에 FAILURE 기록 |

```bash
# 20건, 동시 등록 4개, 최대 90초 결과 확인
python3 scripts/load_test.py --count 20 --concurrency 4 --wait-seconds 90

# 30건, 동시 등록 5개, 인위적 2초 지연
python3 scripts/load_test.py --count 30 --concurrency 5 --delay-ms 2000 --wait-seconds 90

# 30건 중 약 30%에서 오류 발생 (난수이므로 실제 개수는 달라짐)
python3 scripts/load_test.py --count 30 --concurrency 5 --error-rate 0.3 --wait-seconds 90
```

등록 속도(HTTP 202)는 AI 완료 속도가 아닙니다. 부하 도구는 로컬 소유 서비스에만 사용하세요. 결과 폴링은 별도 GET 트래픽을 추가합니다. 웹 화면을 열어두면 최근 이력을 2초마다 조회하므로 HTTP 요청 수 측정 시 참고합니다.

```bash
# Worker 정지: 작업을 몇 개 등록하면 PENDING이 쌓임
docker compose stop worker
# 재개: 대기 중 메시지를 소비
docker compose start worker

# AI 서버 정지: Worker가 추론 호출에 실패 (새 요청으로 실험)
docker compose stop ai
# 복구: health가 돌아온 후 새 요청
docker compose start ai
```

AI 서버에 연결되지 않으면 2초 간격으로 최대 30초 동안 다시 시도합니다. AI가 돌려준 오류(4xx·5xx)와 응답 시간 초과는 재시도하지 않습니다. Worker가 도중에 죽으면 90초 뒤부터 다른 Worker가 작업을 이어받고, 3번 중단되면 실패로 끝냅니다. 트랜잭셔널 아웃박스, 인증과 운영 보안은 구현하지 않았습니다. 비교할 때는 새 요청을 만듭니다.

## 6. PostgreSQL 확인

```bash
docker compose exec postgres psql -U labuser -d monitoring_lab
```

```sql
\dt
SELECT id, sample, status, label, inference_ms, created_at
FROM jobs_inferencejob ORDER BY created_at DESC LIMIT 10;
SELECT status, count(*) FROM jobs_inferencejob GROUP BY status;
\q
```

DBeaver 연결: Host `localhost`, Port `5433`, Database `monitoring_lab`, User `labuser`, Password `labpassword`. `.env` 변경 시 실제 값 사용. DB가 이미 생성된 이후에는 `.env` 비밀번호만 바꿔도 기존 DB 계정 비밀번호가 자동 변경되지 않습니다.

업무 테이블은 `jobs_inferencejob` 한 개입니다. Django auth 등의 기본 시스템 테이블도 생성됩니다.

| 컬럼/응답 필드 | 의미 |
|---|---|
| id | UUID, 전 구간 로그 연결 키 |
| sample, delay_ms, force_error | 요청 설정 |
| status | PENDING → RUNNING → SUCCESS/FAILURE |
| label, confidence | 실제 AI 예측 라벨과 모델 확률 |
| inference_ms | AI 이미지 읽기+전처리+ONNX 실행+후처리 시간 (인위 지연 제외) |
| ai_total_ms | FastAPI predict 함수 내부 전체 시간 (인위 지연 포함, HTTP 왕복 제외) |
| error | 실패 내용 |
| created_at, started_at, finished_at | 작업 생성/시작/완료 시각 |
| queue_ms (API 계산값) | created_at → started_at, DB 생성 후 등록/큐 대기 포함 |
| total_ms (API 계산값) | created_at → finished_at, 브라우저 왕복은 제외 |

## 7. 파일 구조와 역할

```text
ai_monitoring_lab/
├── compose.yaml                  # 서비스 5개
├── compose.override.yaml         # Prometheus·Grafana 추가 (총 7개)
├── monitoring/                   # 수집 설정, 대시보드·알림 규칙
├── k8s-monitoring/               # Kubernetes 설정 12개
├── ci/                           # CI 설정값, 추론 검사
├── deploy/                       # EC2 배포·복구, AI 서버 전환
├── docs/                         # 규약·보고서·증명 자료
├── env.sample                    # cp env.sample .env
├── README.md                     # 이 안내서
├── ai/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                   # FastAPI /predict, /health
│   ├── inference.py              # 모델 다운로드·로드·추론
│   └── samples/                  # 제공되는 JPG 2장과 출처
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   ├── config/                   # settings, urls, celery, wsgi
│   ├── jobs/
│   │   ├── models.py             # PostgreSQL ORM
│   │   ├── serializers.py        # 입력 검증, 결과 JSON
│   │   ├── views.py              # 작업 등록, 상태 조회, health
│   │   ├── urls.py               # DRF router
│   │   ├── tasks.py              # Celery Worker 작업 함수
│   │   ├── services.py           # FastAPI HTTP 호출, 연결 실패 재시도
│   │   ├── tests.py              # DRF/Worker 단위 테스트
│   │   └── migrations/          # 최초 마이그레이션
│   └── templates/index.html      # HTML/CSS/JS 단일 페이지
└── scripts/
    ├── smoke_test.py             # 실제 통합 확인
    ├── load_test.py              # 부하 요청 발생
    └── k8s_scenario.py           # 통합 장애 시나리오 (복구·자동 확장)
```

### 설치 라이브러리

| 위치 | 패키지 | 목적 |
|---|---|---|
| backend | Django, djangorestframework | ORM, HTTP API, 화면 |
| backend | celery[redis] | 비동기 작업 및 Redis 클라이언트 |
| backend | psycopg[binary] | PostgreSQL 드라이버 |
| backend | requests | Worker → FastAPI HTTP |
| backend | gunicorn | Django WSGI 서버 |
| ai | fastapi, uvicorn | 모델 API 서버 |
| ai | onnxruntime, numpy, Pillow | CPU 추론·전처리 |
| ai | huggingface-hub | 모델 및 클래스 파일 다운로드 |

직접 의존성 버전은 각 requirements.txt에 고정되어 있습니다. 하위 의존성은 pip가 해결하므로 완전한 lockfile은 아닙니다. 설치 후 `docker compose exec backend pip freeze` / `docker compose exec ai pip freeze`로 전체 목록 확인 가능합니다.

### AI 모델

- Hugging Face: https://huggingface.co/Heliosoph/mobilenetv2-onnx (Apache-2.0, 모델 약 14MB)
- 원본 ONNX Model Zoo: https://huggingface.co/onnxmodelzoo/mobilenetv2-12
- `mobilenetv2-12.onnx` 및 `imagenet-classes.json` 다운로드, `HF_REVISION`으로 고정.
- 224×224 RGB, ImageNet 1000 클래스, CPUExecutionProvider, 모델은 시작 시 한 번만 로드.
- 가중치 자체는 ZIP에 포함하지 않았습니다. 최초 실행 시 공개 저장소에서 받아 사용하며 별도 Hugging Face 토큰은 필요하지 않습니다. 사진은 공개 샘플 두 장을 ZIP에 포함했습니다. 이미지 출처는 `ai/samples/SOURCES.md` 참고.
- 모델을 새로 학습하거나 배추 불량 판정을 하지 않습니다.

## 8. 종료 / 다시 시작 / 문제 해결

```bash
docker compose down        # 컨테이너만 종료; DB와 모델 캐시는 유지
docker compose up -d --wait --wait-timeout 600
# 코드 변경 후 이미지 재빌드
docker compose up -d --build --wait --wait-timeout 600
```

아래는 **DB 이력, Redis 작업, 모델 캐시를 모두 삭제**합니다. 초기화가 필요한 경우만 사용하세요.

```bash
docker compose down -v
```

| 현상 | 확인 방법 |
|---|---|
| docker command not found | Docker Desktop 실행, WSL Integration 확인 |
| address already in use | `.env`의 DJANGO_PORT, AI_PORT, DB_PORT를 변경한 후 `docker compose up -d` |
| ai unhealthy | `docker compose logs --tail=100 ai` (Hugging Face 다운로드, 인터넷, 모델 로드 확인) |
| backend unhealthy | `docker compose logs --tail=100 backend postgres redis` (migrate, DB 접속 확인) |
| worker unhealthy/PENDING 지속 | `docker compose logs --tail=100 worker`; `docker compose exec worker celery -A config inspect ping` |
| FAILURE | 화면 error 필드 및 동일 job_id로 worker/ai 로그 확인 |

## 9. 검증 범위

- Docker Compose 7개 서비스 실행, 통합 테스트 통과, Prometheus 수집 대상 5개 UP, Discord 알림 발생·해제까지 확인했습니다 ([10번 문서](docs/10_시스템모니터링및최적화보고서.md)).
- Kubernetes는 단일 노드 Minikube에서 배포와 복구·확장 실험을 확인했습니다 ([12번 문서](docs/12_서비스배포및운영보고서.md)).
- 로컬 실행용 코드입니다. 인증과 외부 공개용 보안은 없습니다.

## 10. Kubernetes 실행

Docker Desktop, minikube, 여유 RAM 8GiB가 필요합니다. Compose 서비스는 `docker compose stop`으로 먼저 정지합니다.

```bash
./scripts/deploy_k8s.sh                 # 최초 1회: 클러스터 생성, 이미지 전달, 순서대로 배포
./scripts/start_k8s.sh                  # 켜기 + 포트포워딩 (재부팅 뒤에도 이 명령)
python3 scripts/setup_grafana_k8s.py    # 최초 1회: 데이터 소스·대시보드·Discord 알림 등록
python3 scripts/smoke_test.py --base http://localhost:18000 --ai http://localhost:18001
python3 scripts/k8s_scenario.py         # 통합 장애 시나리오 (약 6분)
./scripts/stop_k8s.sh                   # 끄기 (데이터 유지)
```

| 서비스 | 주소 |
|---|---|
| Django | http://localhost:18000 |
| FastAPI | http://localhost:18001/docs |
| Prometheus | http://localhost:19090/targets |
| Grafana | http://localhost:13000 (admin / `01-config.yaml`의 초기 비밀번호) |

Kubernetes의 DB·Grafana는 Compose와 별개의 새 저장공간을 씁니다. `11-hpa.yaml`은 HPA 실험 때만 적용합니다.
