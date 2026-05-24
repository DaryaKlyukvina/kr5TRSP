"""Роутер администратора (Задание 4)."""
from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user_with_role, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


def _require_admin(user: dict = Depends(get_current_user_with_role)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")
    return user


@router.get("/stats")
def get_stats(
    user: dict = Depends(_require_admin),
    store: TaskStorage = Depends(get_storage),
):
    tasks = store.all_tasks()
    by_status: dict[str, int] = {}
    for t in tasks:
        by_status[t["status"]] = by_status.get(t["status"], 0) + 1
    return {"total_tasks": len(tasks), "by_status": by_status}


@router.delete("/tasks/{task_id}")
def admin_delete_task(
    task_id: int,
    user: dict = Depends(_require_admin),
    store: TaskStorage = Depends(get_storage),
):
    if not store.delete(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted by admin"}
