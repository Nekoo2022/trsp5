from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.dependencies import get_current_user, get_storage
from app.schemas import Task, TaskCreate, TaskStatus, TaskStatusUpdate, User

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _get_owned_task(store, task_id: int, owner_id: int) -> Task:
    task = store.get_task(task_id)
    if task is None or task.owner_id != owner_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    store=Depends(get_storage),
) -> Task:
    task = Task(
        id=store.get_next_id(),
        title=payload.title,
        description=payload.description,
        status=payload.status,
        priority=payload.priority,
        owner_id=current_user.id,
    )
    return store.create_task(task)


@router.get("", response_model=list[Task])
def list_tasks(
    current_user: Annotated[User, Depends(get_current_user)],
    store=Depends(get_storage),
    status: TaskStatus | None = Query(default=None),
    min_priority: int | None = Query(default=None, ge=1, le=5),
) -> list[Task]:
    tasks = store.list_tasks(current_user.id)
    if status is not None:
        tasks = [task for task in tasks if task.status == status]
    if min_priority is not None:
        tasks = [task for task in tasks if task.priority >= min_priority]
    return tasks


@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    store=Depends(get_storage),
) -> Task:
    return _get_owned_task(store, task_id, current_user.id)


@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    store=Depends(get_storage),
) -> Task:
    task = _get_owned_task(store, task_id, current_user.id)
    updated = task.model_copy(update={"status": payload.status})
    return store.update_task(updated)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    store=Depends(get_storage),
) -> None:
    _get_owned_task(store, task_id, current_user.id)
    store.delete_task(task_id)
