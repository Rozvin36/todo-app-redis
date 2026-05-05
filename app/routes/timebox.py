import uuid
import redis
from fastapi import APIRouter
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
from starlette.exceptions import HTTPException

from app.cpud import get_task_from_redis_or_db, defend_server_from_redis
from app.dependencies import get_db, get_redis
from app.schemas import GetTaskSchema, Token

timebox = APIRouter(tags=["tasks"])


@timebox.post("/tasks/{task_id}/share", status_code=status.HTTP_201_CREATED)
async def generate_token(task_id : uuid.UUID, database : AsyncSession = Depends(get_db),
                         redis_client : redis.asyncio.Redis = Depends(get_redis)) -> Token:
    if not await defend_server_from_redis(redis_client):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)

    schema: GetTaskSchema = await get_task_from_redis_or_db(task_id, database, redis_client)
    new_token = uuid.uuid4()
    await redis_client.set(f"share:{new_token}", task_id, ex=3600)
    return Token(token=new_token)


@timebox.get("/tasks/shared/{token}", status_code=status.HTTP_200_OK)
async def get_task_shared(token : uuid.UUID, database : AsyncSession = Depends(get_db),
                         redis_client : redis.asyncio.Redis = Depends(get_redis)) -> GetTaskSchema:
    if not await defend_server_from_redis(redis_client):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
    task_id = await redis_client.get(f"share:{token}")
    if not task_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return await get_task_from_redis_or_db(task_id, database, redis_client)
