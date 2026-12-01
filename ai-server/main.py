from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from api.recommend import router as recommend_router
from redis.asyncio import Redis
import json


app = FastAPI(title="AI Recommendation Server")

# Redis 연결 설정 (Docker 서비스명 'redis' 사용)
import os  # [노트와 다름] 로컬 실행도 되도록 환경변수 우선
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

app.include_router(recommend_router)


@app.get("/")
def root():
    return {"message": "AI server is running"}


@app.websocket("/ws/task/{task_id}")
async def websocket_endpoint(websocket: WebSocket, task_id: str):
    """
    클라이언트가 task_id를 가지고 웹소켓에 접속하면,
    해당 task의 완료 알림을 Redis에서 기다렸다가 전송합니다.
    """
    await websocket.accept()

    # 비동기 Redis 객체 생성
    redis = Redis.from_url(REDIS_URL)
    pubsub = redis.pubsub()
    channel_name = f"task_result_{task_id}"

    # 해당 task_id를 채널 이름으로 구독
    await pubsub.subscribe(channel_name)

    try:
        # 메시지를 무한 루프로 기다림
        async for message in pubsub.listen():
            if message["type"] != "message":
                continue

            raw_data = message["data"]

            # bytes로 오면 문자열로 변환
            if isinstance(raw_data, bytes):
                raw_data = raw_data.decode("utf-8")

            data = json.loads(raw_data)

            # Celery가 보낸 결과를 그대로 전달
            await websocket.send_json(data)

            # 결과 전송 후 연결 종료 (1회성 알림)
            break

    except WebSocketDisconnect:
        print(f"Client disconnected from task: {task_id}")

    finally:
        await pubsub.unsubscribe(channel_name)
        await pubsub.close()
        await redis.close()
        await websocket.close()
