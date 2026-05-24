def _headers(user_id: int, role: str = "user") -> dict[str, str]:
    return {"X-User-Id": str(user_id), "X-User-Role": role}


def _create_task(client, user_id: int, **overrides):
    payload = {
        "title": "Тестовая задача",
        "description": "Описание",
        "status": "todo",
        "priority": 3,
    }
    payload.update(overrides)
    return client.post("/tasks", json=payload, headers=_headers(user_id))


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers=_headers(10, "user"))

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_missing_user_id_returns_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_cannot_access_admin_stats(client):
    _create_task(client, user_id=10)

    response = client.get("/admin/stats", headers=_headers(10, "user"))

    assert response.status_code == 403


def test_admin_receives_all_tasks_stats(client):
    _create_task(client, user_id=10, status="todo")
    _create_task(client, user_id=10, status="todo", title="Вторая задача")
    _create_task(client, user_id=20, status="in_progress", title="Чужая задача")
    _create_task(client, user_id=20, status="done", title="Готовая задача")
    _create_task(client, user_id=20, status="done", title="Ещё одна готовая")

    response = client.get("/admin/stats", headers=_headers(1, "admin"))

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 5,
        "by_status": {
            "todo": 2,
            "in_progress": 1,
            "done": 2,
        },
    }


def test_user_cannot_delete_foreign_task(client):
    created = _create_task(client, user_id=10).json()

    response = client.delete(
        f"/tasks/{created['id']}",
        headers=_headers(20, "user"),
    )

    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client):
    created = _create_task(client, user_id=10).json()

    response = client.delete(
        f"/admin/tasks/{created['id']}",
        headers=_headers(1, "admin"),
    )
    get_response = client.get(
        f"/tasks/{created['id']}",
        headers=_headers(10, "user"),
    )

    assert response.status_code == 204
    assert get_response.status_code == 404


def test_openapi_groups_routes_by_tags(client):
    openapi = client.get("/openapi.json").json()
    paths = openapi["paths"]
    all_tags: set[str] = set()

    for methods in paths.values():
        for operation in methods.values():
            all_tags.update(operation.get("tags", []))

    assert {"tasks", "users", "admin"}.issubset(all_tags)

    for path, methods in paths.items():
        if not path.startswith("/tasks"):
            continue
        for operation in methods.values():
            assert "tasks" in operation.get("tags", [])

    for operation in paths["/users/me"].values():
        assert "users" in operation.get("tags", [])

    for operation in paths["/admin/stats"].values():
        assert "admin" in operation.get("tags", [])
