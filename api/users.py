import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, status, HTTPException, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from crud import users as users_crud
from core.models import db_helper, User
from core.schemas.user import UserDemo
from core.auth import (
    verify_password,
    create_access_token,
    create_refresh_token,
    get_current_user,
    get_current_admin,
    oauth2_scheme,
    get_token_uuid,
)
from auth_exceptions import incorrect_username_or_password


get_async_db = Annotated[AsyncSession, Depends(db_helper.session_getter)]

router = APIRouter(
    prefix=settings.api.users_prefix,
    tags=[
        "Users",
    ],
)


@router.get("", response_model=list[UserDemo])
async def get_all_users_with_roles(
    db: get_async_db,
):
    """Служит для демонстрации изменений, которые происходят при деактивации
    пользователей и манипуляций админа"""
    return await users_crud.get_all_users(db)


@router.post("/token")
async def login(
    db: get_async_db,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
):
    """Конечная точка для авторизации. Создает access- и refresh-токены"""
    refresh_id: str = str(uuid.uuid4())
    user = await users_crud.get_user_by_username(db, form_data.username)
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise incorrect_username_or_password

    access_token = create_access_token(
        data={
            "sub": user.username,
            "id": user.id,
        },
        refresh_id=refresh_id,
    )
    refresh_token = create_refresh_token(
        data={
            "sub": user.username,
            "id": user.id,
        },
        refresh_id=refresh_id,
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@router.post("/token/refresh")
async def refresh_access_token(
    db: get_async_db,
    token: Annotated[str, Body()],
):
    """Конечная точка для обновления access- и refresh-токена
    по refresh-токену. Рефреш-токен отправляется в теле запроса"""

    refresh_id: str = str(uuid.uuid4())
    print("Not OK")

    user = await get_current_user(token, db)
    # проверка, не компрометирован ли токен
    await users_crud.check_refresh_token_deactivated(db, get_token_uuid(token))

    access_token = create_access_token(
        data={
            "sub": user.username,
            "id": user.id,
        },
        refresh_id=refresh_id,
    )
    refresh_token = create_refresh_token(
        data={
            "sub": user.username,
            "id": user.id,
        },
        refresh_id=refresh_id,
    )
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    db: get_async_db,
    token: str = Depends(oauth2_scheme),
) -> dict:
    await users_crud.deactivate_refresh_token(db, get_token_uuid(token))
    return {"message": "Успешный выход из системы"}


@router.patch("/deactivate", response_model=UserDemo)
async def account_deletion(
    db: get_async_db,
    user: User = Depends(get_current_user),
    token: str = Depends(oauth2_scheme),
):
    try:
        deactivated_user = await users_crud.deactivate_user(db, user.id)
        await users_crud.deactivate_refresh_token(db, get_token_uuid(token))
        return deactivated_user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.patch("/give_admin_role", response_model=UserDemo)
async def make_admin(
    db: get_async_db,
    user_name: str,
    current_admin: User = Depends(get_current_admin),
):
    try:
        return await users_crud.make_admin(db, user_name)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.patch("/discard_admin_role", response_model=UserDemo)
async def undo_admin(
    db: get_async_db,
    user_name: str,
    current_admin: User = Depends(get_current_admin),
):
    try:
        return await users_crud.undo_admin(db, user_name)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.patch("/deactivate_user", response_model=UserDemo)
async def deactivate_user_by_admin(
    db: get_async_db,
    user_name: str,
    admin: User = Depends(get_current_admin),
):
    """Мягкое удаление юзер админом"""
    try:
        return await users_crud.deactivate_user_by_admin(db, user_name)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
