import datetime
import uuid

from sqlalchemy import String, UUID, DateTime, Enum, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.enum import Status


class TaskORM(Base):
    __tablename__ = 'task'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description : Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[Status] = mapped_column(Enum(Status, name="task_status_enum"),
                                           nullable=False,
                                           default=Status.pending)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
