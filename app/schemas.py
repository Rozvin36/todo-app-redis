from datetime import datetime
import uuid
from pydantic import BaseModel, ConfigDict

from app.enum import Status

class GetTaskSchemaBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class GetTaskSchema(GetTaskSchemaBase):
    id: uuid.UUID
    title: str
    description: str | None = None
    status: Status
    created_at: datetime
    updated_at: datetime

class TasksList(BaseModel):
    tasks: list[GetTaskSchema]
    total: int

class CreateTaskSchema(BaseModel):
    title: str
    description: str | None = None
    status: Status = Status.pending

class UpdateTaskSchema(BaseModel):
    title: str
    description: str | None = None
    status: Status | None = None

class Token(BaseModel):
    token : uuid.UUID