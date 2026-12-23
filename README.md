# vision-ai-lab

비전 AI 실습과 작은 프로젝트를 모은 저장소입니다 (2026-10~).
기초 실습(Python·데이터 분석·ML·DL)은 [ai-dev-basics](https://github.com/wlgptjd333/ai-dev-basics)에 있습니다.

## 폴더

| 기간 | 폴더 | 내용 |
|---|---|---|
| 10/1~10/22 | [`subject07_08_labeling/`](subject07_08_labeling/README.md) | 조각김치 이물검출 팀 프로젝트 (라벨링 → YOLO). 저장소는 팀 저장소 링크 |
| 10/23~11/5 | [`subject09_machinevision/`](subject09_machinevision/README.md) | OpenCV 규칙 기반 머신비전, FastAPI AI 서빙, 콩잎 질병 분류 API |
| 11/6~11/19 | [`subject10_pose_action/`](subject10_pose_action/README.md) | YOLO Pose 자세추정·동작분석 (Keypoint Dataset·QA·사람 단위 Split·Random Forest Baseline·Sliding Window 실시간 인식, uv 프로젝트). 이 주제를 이어 만든 개인 프로젝트는 [store-anomaly-service](https://github.com/wlgptjd333/store-anomaly-service) |
| 11/10~11/13 (비솔 촬영) | [`subject12_vicon_web/`](subject12_vicon_web/README.md) | VICON 모션캡처 GLB → FastAPI·Three.js 재생·3D JSON, 웹캠 YOLO Pose 따라하기 비교 |
| 11/20~ | [`product_review_service/`](product_review_service/README.md) | 상품 리뷰 서비스: Django·DRF 서비스 서버 + FastAPI AI 서버 분리 (1~24단계: DRF·JWT·템플릿, PostgreSQL, 크롤링, e5 임베딩 유사도 분석, Celery·Redis 비동기, Docker Compose, WebSocket, pgvector, Soft Delete) |
| 11/23~ | [`django_tutorial/`](django_tutorial/README.md) | Django 공식 튜토리얼 polls 따라하기 (Part1~3: 모델·admin·뷰·템플릿·CSS) + movies 실습 |
| 12/1~ | [`subject11_synthetic_data/`](subject11_synthetic_data/README.md) | 합성데이터 생성·보강 (1일차: Augmentation·Metadata·VAE, 2일차: DCGAN·WGAN-GP·Diffusion 비교·Domain Gap 검수, Apple Red 1 / Banana 1, 3일차: Cut-Paste로 Detection 이미지·YOLO BBox 자동 생성, Automatic·Human QA, Rotation ±15°/±30° 비교, uv 프로젝트) |
| 12/16~ | [`subject13_ai_monitoring_lab/`](subject13_ai_monitoring_lab/docs/10_시스템모니터링및최적화보고서.md) | AI 서빙 파이프라인 모니터링: Django·Celery·Redis·FastAPI(MobileNetV2 ONNX)·PostgreSQL에 Prometheus 계측(M01~M06)·Grafana 대시보드, 부하 실험 A~D로 Worker 대기 병목 분석, Grafana → Discord 지연 알림(Firing·Resolved). [Kubernetes(Minikube) 배포](subject13_ai_monitoring_lab/docs/12_서비스배포및운영보고서.md)로 자동 복구·HPA 확인, Worker 확장으로 평균 대기 14.16초 → 6.57초 |

## 따로 있던 저장소에서 합친 폴더

커밋 기록을 유지한 채 `git subtree`로 옮겼습니다 (2026-11-04, `subject10_pose_action`은 2026-11-06부터). 원래 저장소의 태그는 앞에 접두어를 붙여 옮겼습니다.

| 폴더 | 원래 저장소 | 태그 접두어 |
|---|---|---|
| `subject09_machinevision/rule_based/` | machine-vision-pipeline | `s09-rule/` |
| `subject09_machinevision/fastapi_sentiment/` | fastapi-sentiment-api | `s09-sentiment/` |
| `subject09_machinevision/fastapi_resnet18/` | (로컬 전용이었음) | `s09-resnet18/` |
| `subject10_pose_action/` | WSL `~/ai_vision/subject10_pose_action` (로컬, 작업하며 계속 커밋) | — |
| `subject12_vicon_web/` | WSL `~/ai_vision/subject12_vicon_web` (로컬) | — |
| `product_review_service/` | WSL `~/ai_vision/product-review-service` (로컬, 작업하며 계속 커밋) | — |
| `django_tutorial/` | WSL `~/djangotutorial` (로컬, 작업하며 계속 커밋) | — |
| `subject11_synthetic_data/` | WSL `~/ai_vision/subject11_synthetic_data` (로컬, 작업하며 계속 커밋) | — |
| `subject13_ai_monitoring_lab/` | WSL `~/ai_vision/ai_monitoring_lab` (로컬) | — |

## 공통 규칙

- 하위 프로젝트마다 자기 `.venv`와 의존성 파일(`requirements.txt` 또는 `subject10_pose_action`부터 `pyproject.toml`+`uv.lock`)을 둡니다. 실행은 해당 폴더에서 합니다.
- 데이터셋, 원본 사진, 모델 가중치, `.env`는 올리지 않습니다. 받는 방법은 각 폴더 README에 적습니다.
- `compose.yaml`의 DB 비밀번호는 내 PC Docker 안에서만 쓰는 로컬 실습용 기본값입니다.
