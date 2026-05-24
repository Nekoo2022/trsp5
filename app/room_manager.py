from collections import defaultdict

from fastapi import WebSocket


class RoomManager:
    def __init__(self) -> None:
        self._rooms: dict[str, dict[str, WebSocket]] = defaultdict(dict)

    def clear(self) -> None:
        self._rooms.clear()

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms[room_id][username] = websocket

    async def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self._rooms.get(room_id)
        if room is None:
            return
        if room.get(username) is websocket:
            del room[username]
        if not room:
            del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict) -> None:
        room = self._rooms.get(room_id, {})
        for connection in list(room.values()):
            await connection.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return sorted(self._rooms.get(room_id, {}).keys())


room_manager = RoomManager()
