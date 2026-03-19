from collections.abc import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import User, Note

async def get_current_user_notes(
        db: AsyncSession,
        user_id: int,
) -> Sequence[Note]:
    result = await db.scalars(
        select(Note)
        .filter(Note.author_id == user_id)
    )
    return result.all()

async def create_note(
        db: AsyncSession,
        user_id: int,
        content: str,
) -> Note:
    new_note = Note(content=content, author_id=user_id)
    db.add(new_note)
    await db.commit()
    await db.refresh(new_note)
    return new_note

async def delete_note(
        db: AsyncSession,
        user_id: int,
        note_id: int,
) -> None:
    note = await db.scalar(
        select(Note).filter(Note.id == note_id)
    )
    if not note or note.author_id != user_id:
        raise ValueError("Not allowed to delete this note")
    await db.delete(note)
    await db.commit()