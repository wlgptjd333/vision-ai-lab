# Vision AI Lab

비전 AI를 서비스로 옮길 때 부딪히는 문제를 하나씩 작게 만들어 보고 측정하는 저장소입니다.
데이터 만들기, 동작 인식, 서빙, 모니터링을 각각 독립된 프로젝트로 나눴습니다.

## 프로젝트

| 프로젝트 | 하는 일 | 기술 |
|---|---|---|
| [**AI Serving Monitoring**](subject13_ai_monitoring_lab/) | 추론 파이프라인에 지표 6종을 심고, 부하 실험으로 병목을 찾아 알림까지 연결. Kubernetes에서 자동 복구와 확장 확인 | Prometheus, Grafana, Celery, ONNX, Kubernetes |
| [**VICON Motion Web**](subject12_vicon_web/) | 모션캡처 동작 17개를 웹에서 3D로 재생하고, 웹캠으로 따라 한 동작을 채점 | Three.js, FastAPI, YOLO Pose, DTW |
| [**Review Service**](product_review_service/) | 서비스 서버와 AI 서버를 분리한 상품 리뷰 플랫폼. 의미가 비슷한 리뷰 검색 | Django, DRF, FastAPI, pgvector, WebSocket |
| [**Pose Action Recognition**](subject10_pose_action/) | 관절 시퀀스로 동작을 분류하는 데이터 검수, 사람 단위 분할, 실시간 추론 | YOLO Pose, scikit-learn, OpenCV |
| [**Synthetic Data**](subject11_synthetic_data/) | 적은 데이터를 늘리는 방법 비교: 증강, VAE, GAN, Diffusion, Cut-Paste | PyTorch, Diffusers, YOLO |
| [**Machine Vision**](subject09_machinevision/) | 규칙 기반 외관 검사부터 이상 탐지와 모델 서빙까지 | OpenCV, PyTorch, FastAPI |
| [**Kimchi Inspection**](subject07_08_labeling/) | 조각김치 이물 검출 팀 프로젝트 링크와 맡은 부분 | YOLO11, Django |
| [Django Tutorial](django_tutorial/) | Django 공식 튜토리얼 구현 | Django |

## 측정으로 병목 찾기

[AI Serving Monitoring](subject13_ai_monitoring_lab/docs/10_시스템모니터링및최적화보고서.md)에서 30건을 동시 4개로 보내고, AI 서버에 2초 지연을 넣어 비교했습니다.

| 최고값 | 지연 없음 | 2초 지연 |
|---|---:|---:|
| 모델 계산 | 12.1 ms | 11.9 ms |
| 작업 대기 | 245 ms | **26.2초** |
| 전체 완료 | 269 ms | **30.3초** |

모델은 그대로인데 전체 시간이 100배 넘게 늘었습니다. 지연 동안 Worker 2개가 묶여 대기열이 쌓였기 때문입니다. 모델을 빠르게 하는 것보다 대기 시간을 먼저 봐야 한다는 결론을 얻었고, 지연이 1초를 넘으면 Discord로 알리도록 했습니다.

같은 조건을 [Kubernetes](subject13_ai_monitoring_lab/docs/12_서비스배포및운영보고서.md)에서 Worker만 1개에서 2개로 늘려 다시 재니, 평균 대기가 14.16초에서 6.57초로 줄었습니다(각 1회 측정).

![Grafana 대시보드](subject13_ai_monitoring_lab/docs/images/monitoring/C_grafana.png)

## 이어진 프로젝트

여기서 시작해 독립 저장소로 키운 것들입니다.

- [store-anomaly-service](https://github.com/wlgptjd333/store-anomaly-service): 무인 상점 이상행동 인식 서비스
- [bean-leaf-disease-api](https://github.com/wlgptjd333/bean-leaf-disease-api): 콩잎 질병 분류 모델 개선과 서빙 측정
- [machine-vision-pipeline](https://github.com/wlgptjd333/machine-vision-pipeline): 외관 검사 파이프라인
- [fastapi-sentiment-api](https://github.com/wlgptjd333/fastapi-sentiment-api): 감정분석 모델 비동기 서빙

## 실행

프로젝트마다 가상환경과 의존성이 따로 있습니다. 실행 방법은 각 폴더의 README를 따릅니다.
데이터셋, 딥러닝 모델 가중치, `.env`는 저장소에 없습니다. `compose.yaml`의 DB 비밀번호는 로컬 전용 기본값입니다.

<sub>일부 프로젝트는 공개 튜토리얼과 참고 자료의 예제를 바탕으로 했습니다. 하위 폴더 여러 개는 원래 저장소의 커밋 기록을 유지한 채 합쳤습니다.</sub>
