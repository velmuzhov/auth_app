from pydantic import BaseModel, SecretStr
from core.schemas.note import NoteRead

class BaseUser(BaseModel):
    username: str

class UserCreate(BaseUser):
    password: SecretStr

class UserReadWithNotes(BaseUser):
    id: int
    role: str
    is_active: bool
    notes: list[NoteRead]

class UserDemo(BaseUser):
    """Схема для тестирования """
    id: int
    role: str
    is_active: bool