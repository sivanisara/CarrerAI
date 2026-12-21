import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Provide a FastAPI test client backed by a temporary SQLite database."""
    test_db_path = tmp_path / "test_careerai.db"
    monkeypatch.setattr(db, "DATABASE_PATH", test_db_path)
    with TestClient(app) as test_client:
        yield test_client
