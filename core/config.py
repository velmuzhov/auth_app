from pathlib import Path
from pydantic import BaseModel
from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class RunConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000


class ApiPrefix(BaseModel):
    prefix: str = "/api"
    users_prefix: str = "/users"
    notes_prefix: str = "/notes"


class Auth(BaseModel):
    access_token_expires_minutes: int = 30
    refresh_token_expire_days: int = 3
    secret_key: str = "SECRET_KEY_WITH_AT_LEAST_32_BYTES_AS_THEY_SAY"
    algorithm: str = "HS256"


class DatabaseConfig(BaseModel):
    url: str = "postgresql+asyncpg://user:password@pg:5432/auth_app"
    echo: bool = False
    echo_pool: bool = False
    pool_size: int = 50
    max_overflow: int = 10


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="FASTAPI__",
    )

    run: RunConfig = RunConfig()
    api: ApiPrefix = ApiPrefix()
    db: DatabaseConfig = DatabaseConfig()
    auth: Auth = Auth()


settings = Settings()
