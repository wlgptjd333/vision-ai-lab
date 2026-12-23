# 조각김치 이물 검출

6인 팀 프로젝트입니다. 코드와 문서는 팀 저장소에 있고, 여기에는 링크만 둡니다.

- 팀 저장소: [ariuck/group_3](https://github.com/ariuck/group_3) (진행 중)
- 1단계: 라벨링·검수 도구를 만들고 사진 900장을 교차검수
- 2단계: 검수한 라벨로 YOLO11 학습·평가
- 3단계: Django, FastAPI, Celery 검사 서비스와 모델 개선

## 내가 맡은 부분

- 라벨 무결성 검증과 폴더 탐색 기능 개발, 사진 350장 검수
- 모델 개선 실험: 라벨 보정, 합성 데이터, 모델 결합 비교
- 검사 서비스: DB와 REST API, Docker 구성, Prometheus·Grafana 모니터링, CI
