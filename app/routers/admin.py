from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_storage, require_admin
from app.schemas import User

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def get_stats(
    _: Annotated[User, Depends(require_admin)],
    store=Depends(get_storage),
) -> dict:
    return store.get_stats()


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_task(
    task_id: int,
    _: Annotated[User, Depends(require_admin)],
    store=Depends(get_storage),
) -> None:
    task = store.get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    store.delete_task(task_id)
