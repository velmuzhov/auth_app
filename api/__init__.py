from fastapi import APIRouter
from core.config import settings
from .users import router as user_router
from .notes import router as note_router

router = APIRouter(
    prefix=settings.api.prefix,
    tags=["API"],
)

router.include_router(user_router)
router.include_router(note_router)
