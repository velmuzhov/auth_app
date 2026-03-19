from datetime import datetime
from pydantic import BaseModel

class BaseNote(BaseModel):
    content: str

class NoteCreate(BaseNote):
    ...
    
class NoteCreateAuto(BaseNote):
    """Для автоматического заполнения таблиц
    на старте приложения"""
    author_name: str

class NoteRead(BaseNote):
    id: int
    author_id: int
    created_at: datetime