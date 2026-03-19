from typing import TYPE_CHECKING
from datetime import datetime, timezone
from sqlalchemy import func, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.models.base import Base

if TYPE_CHECKING:
    from core.models.user import User


def get_now_utc() -> datetime:
    """Возвращает текущую дату и время в UTC"""
    return datetime.now(timezone.utc)


class Note(Base):
    __tablename__ = "note"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=get_now_utc,
        server_default=func.timezone("UTC", func.now()),
    )
    author_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))

    author: Mapped["User"] = relationship("User", back_populates="notes")
