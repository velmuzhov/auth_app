"""Заполнение таблиц mock-данными при старте приложения"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import SecretStr
from core.models import db_helper, User, Note
from core.schemas.user import UserCreate
from core.schemas.note import NoteCreateAuto
from core.auth import hash_password


users: list[UserCreate] = [
    UserCreate(
        username="user1",
        password="password1",  # type: ignore
    ),
    UserCreate(
        username="user2",
        password="password2",  # type: ignore
    ),
    UserCreate(
        username="user3",
        password="password3",  # type: ignore
    ),
    UserCreate(
        username="user4",
        password="password4",  # type: ignore
    ),
    UserCreate(
        username="user5",
        password="password5",  # type: ignore
    ),
]

notes: list[NoteCreateAuto] = [
    NoteCreateAuto(
        content="I see a red door and I want it painted black",
        author_name="user1",
    ),
    NoteCreateAuto(
        content="No colours anymore, I want them to turn black",
        author_name="user1",
    ),
    NoteCreateAuto(
        content="I see the girls walk by dressed in their summer clothes",
        author_name="user2",
    ),
    NoteCreateAuto(
        content="I have to turn my head until my darkness goes",
        author_name="user2",
    ),
    NoteCreateAuto(
        content="I see a line of cars and they're all painted black",
        author_name="user2",
    ),
    NoteCreateAuto(
        content="With flowers and my love, both never to come bac",
        author_name="user3",
    ),
    NoteCreateAuto(
        content="I see people turn their heads and quickly look away",
        author_name="user3",
    ),
    NoteCreateAuto(
        content="Like a newborn baby, it just happens every day",
        author_name="user3",
    ),
    NoteCreateAuto(
        content="I look inside myself and see my heart is black",
        author_name="user3",
    ),
    NoteCreateAuto(
        content="I see my red door, I must have it painted black",
        author_name="user4",
    ),
    NoteCreateAuto(
        content="Maybe then I'll fade away and not have to face the facts",
        author_name="user4",
    ),
    NoteCreateAuto(
        content="It's not easy facing up when your whole world is black",
        author_name="user5",
    ),
    NoteCreateAuto(
        content="No more will my green sea go turn a deeper blue",
        author_name="user5",
    ),
    NoteCreateAuto(
        content="I could not foresee this thing happening to you",
        author_name="user5",
    ),
]


async def fill_db_on_start(db: AsyncSession):
    for user in users:
        db.add(
            User(
                username=user.username,
                hashed_password=hash_password(user.password.get_secret_value()),
            )
        )
    # добавление админа
    db.add(
        User(
            username="admin",
            hashed_password=hash_password("admin_password"),
            role="admin",
        )
    )
    await db.commit()
    for note in notes:
        note_author = await db.scalar(
            select(User).filter(User.username == note.author_name)
        )
        if note_author is not None:
            db.add(
                Note(
                    content=note.content,
                    author_id=note_author.id,
                )
            )

    await db.commit()
