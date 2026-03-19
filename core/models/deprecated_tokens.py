import uuid
from sqlalchemy.orm import Mapped, mapped_column
from core.models.base import Base

class DeprecatedToken(Base):
    """Класс для хранения refresh-токенов, которые
    должны прекратить действовать после logout. При каждой попытке
    обновить access-token проверяется, не дискредитирован ли refresh-token"""

    __tablename__ = "depr_token"

    id: Mapped[int] = mapped_column(primary_key=True)
    token_uuid: Mapped[str]