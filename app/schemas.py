from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


TitleStr = Annotated[str, StringConstraints(min_length=3, max_length=80)]
PriorityInt = Annotated[int, Field(ge=1, le=5)]


class TaskCreate(BaseModel):
    title: TitleStr
    description: str | None = None
    status: TaskStatus
    priority: PriorityInt


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class Task(BaseModel):
    id: int
    title: str
    description: str | None
    status: TaskStatus
    priority: int
    owner_id: int


class User(BaseModel):
    id: int
    role: str
