import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import storage
from app.room_manager import room_manager


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_storage():
    storage.clear_storage()
    room_manager.clear()
    yield
    storage.clear_storage()
    room_manager.clear()
