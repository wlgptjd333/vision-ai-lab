# Vision AI Lab

비전 AI 실험을 모은 저장소입니다. 작게 만들어 보고, 재고, 결과를 남깁니다.
여기서 자란 프로젝트는 별도 저장소로 옮겼습니다.

## 실험

| 폴더 | 내용 | 결과 |
|---|---|---|
| [`subject13_ai_monitoring_lab`](subject13_ai_monitoring_lab/) | AI 추론 파이프라인 모니터링: Prometheus · Grafana · Discord 알림 | 부하 실험으로 지연 원인을 Worker 대기로 좁힘. [보고서](subject13_ai_monitoring_lab/docs/10_시스템모니터링및최적화보고서.md) |
| [`subject12_vicon_web`](subject12_vicon_web/) | VICON 모션캡처를 웹에서 재생하고, 웹캠으로 따라 한 동작과 비교 | 관절각도 8개를 DTW로 맞춰 점수화. YOLO · MediaPipe 안정성 비교 |
| [`product_review_service`](product_review_service/) | Django 서비스 서버와 FastAPI AI 서버를 나눈 상품 리뷰 서비스 | JWT · Celery · WebSocket · pgvector 유사도 검색 |
| [`subject11_synthetic_data`](subject11_synthetic_data/) | 합성 데이터: VAE · GAN · Diffusion · Cut-Paste | 자동 검수는 전부 통과했지만, 사람 검수에서 20장 중 16장 거절 |
| [`subject10_pose_action`](subject10_pose_action/) | YOLO Pose 동작 인식과 실시간 Sliding Window | [store-anomaly-service](https://github.com/wlgptjd333/store-anomaly-service)로 발전 |
| [`subject09_machinevision`](subject09_machinevision/) | 규칙 기반 비전과 모델 서빙 | 아래 별도 저장소로 분리 |
| [`django_tutorial`](django_tutorial/) | Django 공식 튜토리얼 | — |

## 별도 저장소

| 저장소 | |
|---|---|
| [store-anomaly-service](https://github.com/wlgptjd333/store-anomaly-service) | 무인 상점 이상행동 감지 |
| [bean-leaf-disease-api](https://github.com/wlgptjd333/bean-leaf-disease-api) | 콩잎 질병 분류 API |
| [machine-vision-pipeline](https://github.com/wlgptjd333/machine-vision-pipeline) | 제조 외관 검사 파이프라인 |
| [fastapi-sentiment-api](https://github.com/wlgptjd333/fastapi-sentiment-api) | 감정 분석 API |

## 실행

폴더마다 독립된 프로젝트입니다. 의존성(`pyproject.toml` 또는 `requirements.txt`)과 실행 방법은 각 README에 있습니다.
데이터셋, 원본 영상, 모델 가중치, `.env`는 올리지 않습니다.

일부 폴더는 공개 예제나 제공받은 기본 코드에서 출발했습니다. 해당 폴더 README에 적어 두었습니다.
