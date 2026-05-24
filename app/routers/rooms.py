from fastapi import APIRouter

from app.room_manager import room_manager

router = APIRouter(tags=["rooms"])


@router.get("/rooms/{room_id}/users")
def get_room_users(room_id: str) -> dict:
    return {"room_id": room_id, "users": room_manager.get_users(room_id)}
