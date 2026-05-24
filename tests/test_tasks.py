"""Интеграционные тесты для API задач (Задание 1)."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage
from app.dependencies import get_storage


@pytest.fixture(autouse=True)
def clear_storage():
    storage.clear()
    yield
    storage.clear()


client = TestClient(app)

USER_HEADERS = {"X-User-Id": "10"}
OTHER_HEADERS = {"X-User-Id": "99"}


def test_create_task_success():
    r = client.post(
        "/tasks",
        json={"title": "Test task", "status": "todo", "priority": 3},
        headers=USER_HEADERS,
    )
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == "Test task"
    assert data["owner_id"] == 10


def test_create_task_title_too_short():
    r = client.post(
        "/tasks",
        json={"title": "ab", "status": "todo", "priority": 3},
        headers=USER_HEADERS,
    )
    assert r.status_code == 422


def test_create_task_no_header():
    r = client.post(
        "/tasks",
        json={"title": "Some task", "status": "todo", "priority": 1},
    )
    assert r.status_code == 401


def test_create_task_invalid_header():
    r = client.post(
        "/tasks",
        json={"title": "Some task", "status": "todo", "priority": 1},
        headers={"X-User-Id": "abc"},
    )
    assert r.status_code == 401


def test_user_sees_only_own_tasks():
    client.post("/tasks", json={"title": "My task", "status": "todo", "priority": 1}, headers=USER_HEADERS)
    client.post("/tasks", json={"title": "Other task", "status": "todo", "priority": 1}, headers=OTHER_HEADERS)

    r = client.get("/tasks", headers=USER_HEADERS)
    assert r.status_code == 200
    tasks = r.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "My task"


def test_filter_by_status():
    client.post("/tasks", json={"title": "Task 1", "status": "todo", "priority": 2}, headers=USER_HEADERS)
    client.post("/tasks", json={"title": "Task 2", "status": "done", "priority": 2}, headers=USER_HEADERS)

    r = client.get("/tasks", params={"status": "todo"}, headers=USER_HEADERS)
    assert r.status_code == 200
    tasks = r.json()
    assert all(t["status"] == "todo" for t in tasks)


def test_filter_by_min_priority():
    client.post("/tasks", json={"title": "Low", "status": "todo", "priority": 1}, headers=USER_HEADERS)
    client.post("/tasks", json={"title": "High", "status": "todo", "priority": 4}, headers=USER_HEADERS)

    r = client.get("/tasks", params={"min_priority": 3}, headers=USER_HEADERS)
    tasks = r.json()
    assert all(t["priority"] >= 3 for t in tasks)
    assert len(tasks) == 1


def test_update_status():
    r = client.post("/tasks", json={"title": "Task", "status": "todo", "priority": 2}, headers=USER_HEADERS)
    task_id = r.json()["id"]

    r = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers=USER_HEADERS)
    assert r.status_code == 200
    assert r.json()["status"] == "done"


def test_get_task_not_found():
    r = client.get("/tasks/9999", headers=USER_HEADERS)
    assert r.status_code == 404


def test_get_task_of_another_user():
    r = client.post("/tasks", json={"title": "Task", "status": "todo", "priority": 1}, headers=OTHER_HEADERS)
    task_id = r.json()["id"]

    r = client.get(f"/tasks/{task_id}", headers=USER_HEADERS)
    assert r.status_code == 404


def test_delete_task():
    r = client.post("/tasks", json={"title": "Delete me", "status": "todo", "priority": 1}, headers=USER_HEADERS)
    task_id = r.json()["id"]

    r = client.delete(f"/tasks/{task_id}", headers=USER_HEADERS)
    assert r.status_code == 204

    r = client.get(f"/tasks/{task_id}", headers=USER_HEADERS)
    assert r.status_code == 404
