"""
Контрольная работа №5 — FastAPI: тесты, Docker, WebSocket, зависимости
Задания 1, 2, 3, 4
"""
import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import JSONResponse

from app.routers import tasks, users, admin
from app.rooms import room_manager

app = FastAPI(title="КР №5 — Tasks & WebSocket API")

# Подключаем роутеры (Задание 4)
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)

# ---------------------------------------------------------------------------
# Задание 2 — /health (проверка состояния)
# ---------------------------------------------------------------------------
APP_ENV = os.getenv("APP_ENV", "local")


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "env": APP_ENV}

# ---------------------------------------------------------------------------
# Задание 3 — WebSocket чат с комнатами
# ---------------------------------------------------------------------------

@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    websocket: WebSocket,
    room_id: str,
    username: str = Query(default=None),
):
    # Валидация username
    if not username or not username.strip():
        await websocket.close(code=1008)
        return

    username = username.strip()
    await room_manager.connect(room_id, username, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "message":
                text = data.get("text", "")
                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long",
                    })
                else:
                    await room_manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text,
                    })
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, username)


@app.get("/rooms/{room_id}/users", tags=["rooms"])
def get_room_users(room_id: str):
    return {"room_id": room_id, "users": room_manager.get_users(room_id)}
