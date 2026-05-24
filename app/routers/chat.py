from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.room_manager import room_manager

router = APIRouter(tags=["chat"])

MAX_MESSAGE_LENGTH = 300


@router.websocket("/ws/rooms/{room_id}")
async def room_websocket(
    websocket: WebSocket,
    room_id: str,
    username: str | None = Query(default=None),
) -> None:
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return

    username = username.strip()

    await room_manager.connect(room_id, username, websocket)
    await room_manager.broadcast(
        room_id,
        {"type": "user_joined", "room_id": room_id, "username": username},
    )

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") != "message":
                continue

            text = data.get("text", "")
            if len(text) > MAX_MESSAGE_LENGTH:
                await websocket.send_json(
                    {"type": "error", "detail": "Message is too long"},
                )
                continue

            await room_manager.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username, websocket)
