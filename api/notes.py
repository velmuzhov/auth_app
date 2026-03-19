from typing import Annotated
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.auth import get_current_user
from core.schemas.note import NoteRead, NoteCreate
from core.models import db_helper, User
from crud import notes as notes_crud

get_async_db = Annotated[AsyncSession, Depends(db_helper.session_getter)]


router = APIRouter(
    prefix=settings.api.notes_prefix,
    tags=[
        "Notes",
    ],
)


@router.get("", response_model=list[NoteRead])
async def get_all_users_notes(
    db: get_async_db,
    user: User = Depends(get_current_user),
):
    return await notes_crud.get_current_user_notes(db, user.id)


@router.post("", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
async def add_note(
    note: NoteCreate,
    db: get_async_db,
    user: User = Depends(get_current_user),
):
    return await notes_crud.create_note(db, user.id, note.content)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: int,
    db: get_async_db,
    user: User = Depends(get_current_user),
):
    try:
        await notes_crud.delete_note(db, user.id, note_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
