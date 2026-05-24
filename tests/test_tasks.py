def _create_task(client, user_id: int, **overrides):
    payload = {
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты для основных сценариев",
        "status": "todo",
        "priority": 4,
    }
    payload.update(overrides)
    return client.post("/tasks", json=payload, headers={"X-User-Id": str(user_id)})


def test_create_task_success(client):
    response = _create_task(client, user_id=10)

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты для основных сценариев",
        "status": "todo",
        "priority": 4,
        "owner_id": 10,
    }


def test_create_task_title_too_short_returns_422(client):
    response = _create_task(client, user_id=10, title="ab")

    assert response.status_code == 422


def test_create_task_missing_user_header_returns_401(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Подготовить тесты",
            "description": "Описание",
            "status": "todo",
            "priority": 4,
        },
    )

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    _create_task(client, user_id=10, title="Задача пользователя 10")
    _create_task(client, user_id=20, title="Задача пользователя 20")

    response = client.get("/tasks", headers={"X-User-Id": "10"})

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["owner_id"] == 10
    assert data[0]["title"] == "Задача пользователя 10"


def test_list_tasks_filter_by_status_and_min_priority(client):
    _create_task(
        client,
        user_id=10,
        title="Низкий приоритет todo",
        status="todo",
        priority=2,
    )
    _create_task(
        client,
        user_id=10,
        title="Высокий приоритет todo",
        status="todo",
        priority=5,
    )
    _create_task(
        client,
        user_id=10,
        title="Высокий приоритет done",
        status="done",
        priority=5,
    )

    response = client.get(
        "/tasks",
        params={"status": "todo", "min_priority": 4},
        headers={"X-User-Id": "10"},
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Высокий приоритет todo"


def test_update_task_status_success(client):
    created = _create_task(client, user_id=10).json()

    response = client.patch(
        f"/tasks/{created['id']}/status",
        json={"status": "done"},
        headers={"X-User-Id": "10"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_or_missing_task_returns_404(client):
    created = _create_task(client, user_id=10).json()

    foreign = client.get(
        f"/tasks/{created['id']}",
        headers={"X-User-Id": "20"},
    )
    missing = client.get("/tasks/999", headers={"X-User-Id": "10"})

    assert foreign.status_code == 404
    assert missing.status_code == 404


def test_delete_task_success(client):
    created = _create_task(client, user_id=10).json()

    delete_response = client.delete(
        f"/tasks/{created['id']}",
        headers={"X-User-Id": "10"},
    )
    get_response = client.get(
        f"/tasks/{created['id']}",
        headers={"X-User-Id": "10"},
    )

    assert delete_response.status_code == 204
    assert get_response.status_code == 404
