# ResNet-18 이미지 분류 API

ResNet-18을 FastAPI로 서빙하고, 동기 추론과 Redis · Celery 비동기 추론을 비교합니다. 외부 예제 코드를 바탕으로 했습니다.
미세조정까지 마친 버전은 [bean-leaf-disease-api](https://github.com/wlgptjd333/bean-leaf-disease-api)에 있습니다.

| 단계 | 내용 | 상태 |
|---|---|---|
| 01 | `microsoft/resnet-18` 동기 분류 API·화면, `training/finetune.py` | 코드 작성, 원본 모델로 동작 확인 |
| 02 | Redis 캐시, PostgreSQL Job, Celery Worker, 동기·비동기 비교 | 동작 확인, 비교 문서 작성 |
| Fine-tuning | 콩잎 3클래스 (`angular_leaf_spot`, `bean_rust`, `healthy`) | 별도 저장소에서 진행 |

## 문서

- [동기 vs 비동기 비교](reports/sync_async_comparison.md)
- 측정 스크립트: `tools/bench_sync_async.py`

## 실행

```bash
cd ~/fastapi_resnet18 && docker compose up -d
```

```bash
cd ~/fastapi_resnet18 && source .venv/bin/activate && celery -A ai.celery_app:celery_app worker --loglevel=info --pool=solo --concurrency=1
```

```bash
cd ~/fastapi_resnet18 && source .venv/bin/activate && uvicorn main:app --host 127.0.0.1 --port 8000
```

- 동기 화면: http://127.0.0.1:8000/vision/sync/
- 비동기 화면: http://127.0.0.1:8000/vision/async/

측정 (세 개가 모두 켜진 상태에서):

```bash
cd ~/fastapi_resnet18 && source .venv/bin/activate && python -m tools.bench_sync_async --images dataset/test --count 10
```

`dataset/`은 Git에 올리지 않는다. 콩잎 데이터는 Hugging Face `AI-Lab-Makerere/beans`.

## 환경

WSL2 Ubuntu, Python 3.11 (uv), torch 2.15.0+cu132, transformers 4.57.6. 추론은 CPU(`device=-1`).
