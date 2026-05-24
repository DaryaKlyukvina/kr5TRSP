"""In-memory хранилище задач."""
from typing import Optional


class TaskStorage:
    def __init__(self):
        self._tasks: dict[int, dict] = {}
        self._counter: int = 0

    def clear(self):
        self._tasks.clear()
        self._counter = 0

    def create(self, data: dict) -> dict:
        self._counter += 1
        task = {"id": self._counter, **data}
        self._tasks[self._counter] = task
        return task

    def get_by_id(self, task_id: int) -> Optional[dict]:
        return self._tasks.get(task_id)

    def list_for_user(
        self,
        owner_id: int,
        status: Optional[str] = None,
        min_priority: Optional[int] = None,
    ) -> list[dict]:
        result = [t for t in self._tasks.values() if t["owner_id"] == owner_id]
        if status is not None:
            result = [t for t in result if t["status"] == status]
        if min_priority is not None:
            result = [t for t in result if t["priority"] >= min_priority]
        return result

    def update_status(self, task_id: int, status: str) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        task["status"] = status
        return task

    def delete(self, task_id: int) -> bool:
        if task_id not in self._tasks:
            return False
        del self._tasks[task_id]
        return True

    def all_tasks(self) -> list[dict]:
        return list(self._tasks.values())


# Глобальный синглтон (переопределяется в тестах через Depends)
storage = TaskStorage()
