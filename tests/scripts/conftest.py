import pytest
from fastapi.testclient import TestClient

from app import db, office
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Provide a FastAPI test client with temporary SQLite DB and upload directory."""
    test_db_path = tmp_path / "test_careerai.db"
    test_upload_dir = tmp_path / "uploads"
    monkeypatch.setattr(db, "DATABASE_PATH", test_db_path)
    monkeypatch.setattr(office, "UPLOAD_DIR", test_upload_dir)
    with TestClient(app) as test_client:
        yield test_client
