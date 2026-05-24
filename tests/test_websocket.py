def _receive_message(ws):
    while True:
        data = ws.receive_json()
        if data["type"] == "message":
            return data


def test_connect_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice"):
        response = client.get("/rooms/python/users")

        assert response.status_code == 200
        assert response.json() == {"room_id": "python", "users": ["alice"]}


def test_send_and_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.send_json({"type": "message", "text": "Всем привет"})
        data = _receive_message(ws)

    assert data == {
        "type": "message",
        "room_id": "python",
        "username": "alice",
        "text": "Всем привет",
    }


def test_broadcast_to_clients_in_same_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws1.receive_json()

            ws1.send_json({"type": "message", "text": "Общее сообщение"})
            msg1 = _receive_message(ws1)
            msg2 = _receive_message(ws2)

    assert msg1 == msg2 == {
        "type": "message",
        "room_id": "python",
        "username": "alice",
        "text": "Общее сообщение",
    }


def test_messages_not_leak_between_rooms(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws_py:
        ws_py.receive_json()
        ws_py.send_json({"type": "message", "text": "Только для python"})
        msg_py = _receive_message(ws_py)

    with client.websocket_connect("/ws/rooms/java?username=bob") as ws_java:
        event = ws_java.receive_json()

    assert msg_py["text"] == "Только для python"
    assert event == {"type": "user_joined", "room_id": "java", "username": "bob"}


def test_too_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "x" * 301})
        data = ws.receive_json()

    assert data == {"type": "error", "detail": "Message is too long"}


def test_disconnect_removes_user_from_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice"):
        pass

    response = client.get("/rooms/python/users")

    assert response.status_code == 200
    assert response.json() == {"room_id": "python", "users": []}
