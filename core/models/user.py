from typing import TYPE_CHECKING
from sqlalchemy import CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.models.base import Base

if TYPE_CHECKING:
    from core.models.note import Note

class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, index=True)
    hashed_password: Mapped[str]
    role: Mapped[str] = mapped_column(default="basic")
    is_active: Mapped[bool] = mapped_column(default=True)

    notes: Mapped[list["Note"]] = relationship("Note", back_populates="author")


    __table_args__ = (
        CheckConstraint(
            "role in ('basic', 'admin')",
            name="check_role_valid",
        ),
    )