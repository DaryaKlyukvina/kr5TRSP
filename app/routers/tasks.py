"""Роутер задач (Задания 1, 4)."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas import TaskCreate, TaskStatusUpdate, TaskOut
from app.dependencies import get_current_user_with_role, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", status_code=201, response_model=TaskOut)
def create_task(
    task: TaskCreate,
    user: dict = Depends(get_current_user_with_role),
    store: TaskStorage = Depends(get_storage),
):
    return store.create({
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "owner_id": user["id"],
    })


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
    user: dict = Depends(get_current_user_with_role),
    store: TaskStorage = Depends(get_storage),
):
    return store.list_for_user(user["id"], status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    user: dict = Depends(get_current_user_with_role),
    store: TaskStorage = Depends(get_storage),
):
    task = store.get_by_id(task_id)
    if task is None or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    body: TaskStatusUpdate,
    user: dict = Depends(get_current_user_with_role),
    store: TaskStorage = Depends(get_storage),
):
    task = store.get_by_id(task_id)
    if task is None or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return store.update_status(task_id, body.status)


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    user: dict = Depends(get_current_user_with_role),
    store: TaskStorage = Depends(get_storage),
):
    task = store.get_by_id(task_id)
    if task is None or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    store.delete(task_id)
