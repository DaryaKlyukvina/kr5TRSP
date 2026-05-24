"""Тесты WebSocket (Задание 3)."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.rooms import room_manager

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_rooms():
    room_manager._rooms.clear()
    yield
    room_manager._rooms.clear()


def test_connect_to_room():
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "join"
        assert msg["username"] == "alice"


def test_send_and_receive_message():
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        ws.receive_json()  # join event
        ws.send_json({"type": "message", "text": "Hello!"})
        msg = ws.receive_json()
        assert msg["type"] == "message"
        assert msg["text"] == "Hello!"
        assert msg["username"] == "alice"


def test_two_clients_same_room():
    with client.websocket_connect("/ws/rooms/chat?username=alice") as ws1:
        ws1.receive_json()  # alice join

        with client.websocket_connect("/ws/rooms/chat?username=bob") as ws2:
            ws2.receive_json()  # bob join — получает свой join
            ws1.receive_json()  # alice тоже получает bob's join

            ws1.send_json({"type": "message", "text": "Hi Bob!"})

            msg_alice = ws1.receive_json()
            msg_bob = ws2.receive_json()

            assert msg_alice["text"] == "Hi Bob!"
            assert msg_bob["text"] == "Hi Bob!"


def test_different_rooms_dont_mix():
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        ws1.receive_json()  # join

        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json()  # join

            ws2.send_json({"type": "message", "text": "Only for room2"})
            msg_bob = ws2.receive_json()
            assert msg_bob["text"] == "Only for room2"
            # ws1 не должен получить ничего из room2
            # (проверяем через HTTP-эндпоинт пользователей)
            r = client.get("/rooms/room1/users")
            assert "bob" not in r.json()["users"]
            assert "alice" in r.json()["users"]


def test_message_too_long():
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        ws.receive_json()  # join
        ws.send_json({"type": "message", "text": "x" * 301})
        msg = ws.receive_json()
        assert msg["type"] == "error"
        assert "too long" in msg["detail"].lower()


def test_user_removed_after_disconnect():
    with client.websocket_connect("/ws/rooms/myroom?username=alice") as ws:
        ws.receive_json()  # join
        r = client.get("/rooms/myroom/users")
        assert "alice" in r.json()["users"]

    # После отключения
    r = client.get("/rooms/myroom/users")
    assert "alice" not in r.json()["users"]
