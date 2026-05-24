"""WebSocket менеджер комнат (Задание 3)."""
from fastapi import WebSocket


class RoomManager:
    def __init__(self):
        # {room_id: {username: WebSocket}}
        self._rooms: dict[str, dict[str, WebSocket]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self._rooms:
            self._rooms[room_id] = {}
        self._rooms[room_id][username] = websocket
        await self.broadcast(room_id, {
            "type": "join",
            "room_id": room_id,
            "username": username,
            "message": f"{username} joined the room",
        })

    def disconnect(self, room_id: str, username: str):
        if room_id in self._rooms:
            self._rooms[room_id].pop(username, None)
            if not self._rooms[room_id]:
                del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict):
        sockets = list((self._rooms.get(room_id) or {}).values())
        for ws in sockets:
            try:
                await ws.send_json(payload)
            except Exception:
                pass

    def get_users(self, room_id: str) -> list[str]:
        return list((self._rooms.get(room_id) or {}).keys())


room_manager = RoomManager()
