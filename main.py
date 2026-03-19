from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from core.models import Base, db_helper
from core.config import settings
from fill_db import fill_db_on_start
from api import router as api_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with db_helper.engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    async with db_helper.session_factory() as db:
        await fill_db_on_start(db)
    yield


app = FastAPI(
    lifespan=lifespan,
    swagger_ui_init_oauth=None,
)

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=(["*"]),
    allow_methods=["*"],
    allow_credentials=True,
    allow_headers=["*"],
)

if __name__ == "__main__":
    uvicorn.run(
        app="main:app",
        host=settings.run.host,
        port=settings.run.port,
        reload=True,
    )
