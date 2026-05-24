"""Тесты зависимостей и маршрутизации (Задание 4)."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)

USER_HEADERS = {"X-User-Id": "10", "X-User-Role": "user"}
ADMIN_HEADERS = {"X-User-Id": "1", "X-User-Role": "admin"}
OTHER_USER_HEADERS = {"X-User-Id": "20", "X-User-Role": "user"}


@pytest.fixture(autouse=True)
def clear_storage():
    storage.clear()
    yield
    storage.clear()


def test_users_me():
    r = client.get("/users/me", headers=USER_HEADERS)
    assert r.status_code == 200
    data = r.json()
    assert data["id"] == 10
    assert data["role"] == "user"


def test_users_me_no_header():
    r = client.get("/users/me")
    assert r.status_code == 401


def test_user_cannot_access_admin_stats():
    r = client.get("/admin/stats", headers=USER_HEADERS)
    assert r.status_code == 403


def test_admin_gets_stats():
    # Создаём несколько задач через разных пользователей
    client.post("/tasks", json={"title": "Task1", "status": "todo", "priority": 1}, headers=USER_HEADERS)
    client.post("/tasks", json={"title": "Task2", "status": "done", "priority": 2}, headers=OTHER_USER_HEADERS)

    r = client.get("/admin/stats", headers=ADMIN_HEADERS)
    assert r.status_code == 200
    data = r.json()
    assert data["total_tasks"] == 2
    assert "todo" in data["by_status"]
    assert "done" in data["by_status"]


def test_user_cannot_delete_other_task():
    r = client.post("/tasks", json={"title": "Other task", "status": "todo", "priority": 1}, headers=OTHER_USER_HEADERS)
    task_id = r.json()["id"]

    r = client.delete(f"/tasks/{task_id}", headers=USER_HEADERS)
    assert r.status_code == 404


def test_admin_can_delete_any_task():
    r = client.post("/tasks", json={"title": "User task", "status": "todo", "priority": 1}, headers=USER_HEADERS)
    task_id = r.json()["id"]

    r = client.delete(f"/admin/tasks/{task_id}", headers=ADMIN_HEADERS)
    assert r.status_code == 200


def test_swagger_tags_present():
    """Проверяем, что теги tasks/users/admin присутствуют в OpenAPI схеме."""
    r = client.get("/openapi.json")
    assert r.status_code == 200
    tags = {t["name"] for t in r.json().get("tags", [])}
    paths = r.json()["paths"]
    # Проверяем хотя бы одну операцию с каждым тегом
    all_tags = set()
    for path_data in paths.values():
        for method_data in path_data.values():
            all_tags.update(method_data.get("tags", []))
    assert "tasks" in all_tags
    assert "users" in all_tags
    assert "admin" in all_tags


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
