"""Зависимости FastAPI (Задание 4)."""
from fastapi import Header, HTTPException
from app.storage import storage, TaskStorage


def get_current_user(x_user_id: str | None = Header(default=None)) -> dict:
    """
    Читает X-User-Id и X-User-Role из заголовков.
    Возвращает {"id": int, "role": str}.
    """
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header is required")
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")
    return {"id": user_id, "role": "user"}  # роль по умолчанию


def get_current_user_with_role(
    x_user_id: str | None = Header(default=None),
    x_user_role: str | None = Header(default=None),
) -> dict:
    """Расширенная версия с поддержкой X-User-Role (Задание 4)."""
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header is required")
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")
    role = x_user_role or "user"
    return {"id": user_id, "role": role}


def require_admin(user: dict = None):
    """Проверяет, что пользователь — admin. Используется как зависимость."""
    from fastapi import Depends
    # Эта функция используется как фабрика зависимости в роутерах
    if user is None:
        raise HTTPException(status_code=403, detail="Admin role required")
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")
    return user


def get_storage() -> TaskStorage:
    return storage
