from app.database import SessionLocal
from fastapi import Request
import redis.asyncio as redis

# Database
async def get_db():
    async with SessionLocal() as db:
        yield db

# Redis
async def get_redis(request: Request) -> redis.Redis:
    """Dependency для получения Redis клиента"""
    yield request.app.state.redis