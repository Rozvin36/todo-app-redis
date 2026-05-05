import json
from uuid import UUID

import redis
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from app.models import TaskORM
from app.schemas import GetTaskSchema, TasksList

async def defend_server_from_redis(redis_client: redis.asyncio.Redis):
    try:
        await redis_client.ping()
        return True
    except redis.RedisError:
        return False

async def get_tasks_from_db(session: AsyncSession) -> list[TaskORM]:
    """Получить список задач"""
    stmt = select(TaskORM).order_by(TaskORM.created_at.desc())
    result = await session.execute(stmt)
    return result.scalars().all()

async def get_task_from_db(task_id: UUID, session: AsyncSession) -> TaskORM:
    task = await session.get(TaskORM, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task

async def get_tasks_from_redis_or_db(database: AsyncSession, redis_client: redis.asyncio.Redis) -> TasksList:
    redis_ok = await defend_server_from_redis(redis_client)
    if redis_ok:
        cached = await redis_client.get("tasks:all")
    else:
        cached = None

    if not cached:
        # Получаем данные из БД
        value_orm : list[TaskORM] = await get_tasks_from_db(database)
        # Переводим в схемы
        all_tasks : list[GetTaskSchema] = [GetTaskSchema.model_validate(element) for element in value_orm]
        # Кидаем таски в Redis
        if redis_ok:
            await redis_client.set("tasks:all", json.dumps([t.model_dump() for t in all_tasks]), ex=60)
    #достаем из Кэша таски
    else:
        all_tasks : list[GetTaskSchema] = [GetTaskSchema.model_validate(element) for element in json.loads(cached)]
    return TasksList(tasks=all_tasks, total=len(all_tasks))

async def get_task_from_redis_or_db(task_id: UUID, database: AsyncSession,
                                    redis_client: redis.asyncio.Redis) -> GetTaskSchema:
    redis_ok = await defend_server_from_redis(redis_client)
    if redis_ok:
        cached = await redis_client.get(f"tasks:{task_id}")
    else:
        cached = None

    if not cached:
        task: TaskORM = await database.get(TaskORM, task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        schema: GetTaskSchema = GetTaskSchema.model_validate(task)
        if redis_ok:
            await redis_client.set(f"tasks:{task_id}", schema.model_dump_json(), ex=120)
        return schema
    return GetTaskSchema.model_validate_json(cached)

