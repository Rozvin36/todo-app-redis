from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.config import REDIS_URL
from app.database import Base, engine
import redis.asyncio as aioredis
from app.routes import api
from app.routes.limiting import limit_router
from app.routes.timebox import timebox


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        app.state.redis = aioredis.from_url(REDIS_URL, decode_responses=True)
    except Exception as e:
        raise e
    yield
    await app.state.redis.close()
    await engine.dispose()

app = FastAPI(
    title="todo with Redis",
    lifespan=lifespan
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.include_router(api.router)
app.include_router(limit_router)
app.include_router(timebox)