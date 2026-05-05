from datetime import datetime
import json

import redis
from fastapi import APIRouter
from fastapi.params import Depends
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
from starlette.exceptions import HTTPException

from app.cpud import get_tasks_from_db, get_tasks_from_redis_or_db, defend_server_from_redis
from app.dependencies import get_db, get_redis
from app.models import TaskORM
from app.schemas import GetTaskSchema, TasksList

limit_router = APIRouter(tags=["rate_limit"])

@limit_router.get("/tasks/rate-limited", status_code=status.HTTP_200_OK)
async def rate_limited(request: Request, database : AsyncSession = Depends(get_db),
                       redis_client : redis.asyncio.Redis = Depends(get_redis)) -> TasksList:
    if not await defend_server_from_redis(redis_client):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
    ip = request.client.host
    time_now = datetime.now().timestamp()
    reqs = await redis_client.zcard(f"rate_limit:{ip}")
    if not reqs:
        await redis_client.zadd(f"rate_limit:{ip}", {str(time_now): time_now})
    else:
        #чистка старых
        await redis_client.zremrangebyscore(f"rate_limit:{ip}", 0, time_now - 60)
        #пересчет
        reqs = await redis_client.zcard(f"rate_limit:{ip}")
        if reqs >= 3:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS)
        else:
            await redis_client.zadd(f"rate_limit:{ip}", {str(time_now): time_now})
    return await get_tasks_from_redis_or_db(database, redis_client)