from typing import Dict, List

from app.schemas import Task, TaskStatus

_tasks: Dict[int, Task] = {}
_next_id = 1


def clear_storage() -> None:
    global _next_id
    _tasks.clear()
    _next_id = 1


def create_task(task: Task) -> Task:
    _tasks[task.id] = task
    return task


def get_next_id() -> int:
    global _next_id
    task_id = _next_id
    _next_id += 1
    return task_id


def get_task(task_id: int) -> Task | None:
    return _tasks.get(task_id)


def list_tasks(owner_id: int) -> List[Task]:
    return [task for task in _tasks.values() if task.owner_id == owner_id]


def list_all_tasks() -> List[Task]:
    return list(_tasks.values())


def get_stats() -> dict:
    by_status = {status.value: 0 for status in TaskStatus}
    for task in _tasks.values():
        by_status[task.status.value] += 1
    return {
        "total_tasks": len(_tasks),
        "by_status": by_status,
    }


def update_task(task: Task) -> Task:
    _tasks[task.id] = task
    return task


def delete_task(task_id: int) -> bool:
    if task_id not in _tasks:
        return False
    del _tasks[task_id]
    return True
