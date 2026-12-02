import pytest
from fastapi.testclient import TestClient

from app import main
from app.database import initialize_database


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(main, "DB_PATH", db_path)
    initialize_database(db_path)
    with TestClient(main.app) as test_client:
        yield test_client
