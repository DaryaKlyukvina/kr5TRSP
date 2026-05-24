"""Роутер пользователей (Задание 4)."""
from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user_with_role

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def get_me(user: dict = Depends(get_current_user_with_role)):
    return user


@router.get("/{user_id}")
def get_user(user_id: int, user: dict = Depends(get_current_user_with_role)):
    # Упрощённо: возвращаем данные запрашиваемого пользователя
    return {"id": user_id, "requested_by": user["id"]}
