import datetime
import uuid

import redis
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from app.cpud import get_tasks_from_redis_or_db, get_task_from_redis_or_db, get_task_from_db, defend_server_from_redis
from app.dependencies import get_redis, get_db
from app.models import TaskORM

from app.schemas import GetTaskSchema, TasksList, CreateTaskSchema, UpdateTaskSchema

router = APIRouter(tags=["tasks"])

@router.get("/tasks", status_code=status.HTTP_200_OK)
async def get_tasks(database : AsyncSession = Depends(get_db),
                    redis_client : redis.asyncio.Redis = Depends(get_redis)) -> TasksList:
    return await get_tasks_from_redis_or_db(database, redis_client)


@router.get("/tasks/{task_id}", status_code=status.HTTP_200_OK)
async def get_task(task_id : uuid.UUID, database : AsyncSession = Depends(get_db),
                   redis_client : redis.asyncio.Redis = Depends(get_redis)) -> GetTaskSchema:
    return await get_task_from_redis_or_db(task_id, database, redis_client)

@router.post("/tasks", status_code=status.HTTP_201_CREATED)
async def post_task(payload : CreateTaskSchema, database : AsyncSession = Depends(get_db),
                    redis_client : redis.asyncio.Redis = Depends(get_redis)) -> GetTaskSchema:
    task_orm = TaskORM(**payload.model_dump())

    # добавление записи
    database.add(task_orm)
    await database.commit()

    if await defend_server_from_redis(redis_client):
        await redis_client.delete("tasks:all")
    return GetTaskSchema.model_validate(task_orm)


@router.put("/tasks/{task_id}", status_code=status.HTTP_200_OK)
async def put_task(task_id : uuid.UUID, payload : UpdateTaskSchema,
                   database : AsyncSession = Depends(get_db),
                   redis_client : redis.asyncio.Redis = Depends(get_redis)) -> GetTaskSchema:
    task = await get_task_from_db(task_id, database)

    # проверка содержания вывода
    update_data = payload.model_dump(exclude_unset=True)
    if not update_data:
        return GetTaskSchema.model_validate(task)
    # Чистим cache
    if await defend_server_from_redis(redis_client):
        await redis_client.delete("tasks:all")
        await redis_client.delete(f"tasks:{task_id}")

    for key, value in update_data.items():
        setattr(task, key, value)
    task.updated_at = datetime.now()
    await database.commit()
    return GetTaskSchema.model_validate(task)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id : uuid.UUID, database : AsyncSession = Depends(get_db),
                        redis_client : redis.asyncio.Redis = Depends(get_redis)) -> None:
    task = await get_task_from_db(task_id, database)

    # Чистим cache
    if await defend_server_from_redis(redis_client):
        await redis_client.delete("tasks:all")
        await redis_client.delete(f"tasks:{task_id}")
    await database.delete(task)
    await database.commit()