from collections.abc import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import User, DeprecatedToken
from auth_exceptions import token_expire_exception


async def get_user_by_username(
    db: AsyncSession,
    username: str,
) -> User | None:
    user = await db.scalar(select(User).filter(User.username == username))
    return user


async def deactivate_refresh_token(db: AsyncSession, token_uuid: str) -> None:
    """Добавляет после выхода из системы в базу данных refresh-токен,
    чтобы по нему было нельзя больше получить access-токен"""

    token_to_deactivate = DeprecatedToken(token_uuid=token_uuid)
    db.add(token_to_deactivate)
    await db.commit()


async def check_refresh_token_deactivated(db: AsyncSession, token_uuid: str) -> None:
    token_in_db = await db.scalar(
        select(DeprecatedToken).filter(DeprecatedToken.token_uuid == token_uuid)
    )
    if token_in_db:
        raise token_expire_exception


async def get_all_users(db: AsyncSession) -> Sequence[User]:
    users = await db.scalars(select(User))
    return users.all()


async def deactivate_user(db: AsyncSession, id: int) -> User:
    user = await db.scalar(select(User).filter(User.id == id))
    if user is None:
        raise ValueError("User doesn't exist")
    user.is_active = False
    await db.commit()
    await db.refresh(user)
    return user


async def make_admin(db: AsyncSession, user_name: str) -> User:
    user = await db.scalar(select(User).filter(User.username == user_name))
    if user is None:
        raise ValueError("User doesn't exist")
    user.role = "admin"
    await db.commit()
    await db.refresh(user)
    return user


async def undo_admin(db: AsyncSession, user_name: str) -> User:
    user = await db.scalar(select(User).filter(User.username == user_name))
    if user is None:
        raise ValueError("User doesn't exist")
    user.role = "basic"
    await db.commit()
    await db.refresh(user)
    return user


async def deactivate_user_by_admin(db: AsyncSession, user_name: str) -> User:
    user = await db.scalar(select(User).filter(User.username == user_name))
    if user is None:
        raise ValueError("User doesn't exist")
    user.is_active = False
    await db.commit()
    await db.refresh(user)
    return user
