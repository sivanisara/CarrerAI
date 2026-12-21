from contextlib import closing

import pytest

from app import db, office


def test_home_page(client):
    """Verify the root endpoint returns the welcome message."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to CareerAI"}


def test_health_check(client):
    """Verify the health endpoint reports the server is running."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_static_frontend_served(client):
    """Verify the T3-T6 frontend static files are served successfully."""
    for path in ("/static/index.html", "/static/styles.css", "/static/app.js"):
        response = client.get(path)
        assert response.status_code == 200


def test_analyze_resume(client):
    """Verify legacy /analyze returns success and word count for valid text."""
    response = client.post(
        "/analyze",
        json={"resume_text": "Python developer with SQL skills"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["word_count"] == 5


def test_empty_resume(client):
    """Verify legacy /analyze returns an error payload for empty text."""
    response = client.post(
        "/analyze",
        json={"resume_text": ""}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "error"


def test_analyze_resume_too_long(client):
    """Verify Pydantic rejects resume text exceeding the max length limit."""
    response = client.post(
        "/analyze",
        json={"resume_text": "a" * 20001}
    )

    assert response.status_code == 422


def test_upload_valid_pdf(client):
    """Verify a valid PDF is accepted, stored safely, and recorded in SQLite."""
    pdf_bytes = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF"
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("student_resume.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "success"
    assert data["filename"] == "student_resume.pdf"
    assert data["size_bytes"] == len(pdf_bytes)
    assert isinstance(data["resume_id"], int)

    stored_path = office.UPLOAD_DIR / f"{data['resume_id']}.pdf"
    assert stored_path.exists()
    assert stored_path.read_bytes() == pdf_bytes

    with closing(db.get_connection()) as connection:
        row = connection.execute(
            "SELECT id, filename, resume_text FROM resumes WHERE id = ?",
            (data["resume_id"],),
        ).fetchone()
    assert row is not None
    assert row["filename"] == "student_resume.pdf"
    assert row["resume_text"] is None


def test_upload_missing_file_returns_422(client):
    """Verify omitting the resume file field returns HTTP 422."""
    response = client.post("/api/resume/upload")
    assert response.status_code == 422


def test_upload_empty_pdf_returns_400(client):
    """Verify empty PDF uploads are rejected with HTTP 400."""
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("empty.pdf", b"", "application/pdf")},
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_upload_unsupported_extension_returns_400(client):
    """Verify non-PDF file extensions are rejected with HTTP 400."""
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("resume.txt", b"%PDF-1.4 fake", "text/plain")},
    )
    assert response.status_code == 400
    assert "pdf" in response.json()["detail"].lower()


def test_upload_wrong_mime_type_returns_400(client):
    """Verify non-PDF MIME types are rejected even with a .pdf filename."""
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("resume.pdf", b"%PDF-1.4 fake", "image/png")},
    )
    assert response.status_code == 400
    assert "pdf" in response.json()["detail"].lower()


def test_upload_spoofed_pdf_magic_bytes_returns_400(client):
    """Verify renamed non-PDF files lacking the %PDF- header are rejected."""
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("fake.pdf", b"not a real pdf file", "application/pdf")},
    )
    assert response.status_code == 400
    assert "invalid pdf" in response.json()["detail"].lower()


def test_upload_oversized_pdf_returns_413(client):
    """Verify PDF files larger than 5 MB are rejected with HTTP 413."""
    oversized_bytes = b"%PDF-" + (b"0" * office.MAX_FILE_SIZE_BYTES)
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("large.pdf", oversized_bytes, "application/pdf")},
    )
    assert response.status_code == 413
    assert "5 mb" in response.json()["detail"].lower()


@pytest.mark.parametrize(
    ("raw_name", "expected_name"),
    [
        ("../../etc/passwd.pdf", "passwd.pdf"),
        ("..\\..\\windows\\evil.pdf", "evil.pdf"),
    ],
)
def test_upload_sanitizes_path_traversal_filename(client, raw_name, expected_name):
    """Verify traversal paths are stripped and files stay inside UPLOAD_DIR."""
    pdf_bytes = b"%PDF-1.4\n%%EOF"
    response = client.post(
        "/api/resume/upload",
        files={"resume": (raw_name, pdf_bytes, "application/pdf")},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["filename"] == expected_name
    stored_path = (office.UPLOAD_DIR / f"{data['resume_id']}.pdf").resolve()
    assert office.UPLOAD_DIR.resolve() in stored_path.parents
    assert stored_path.exists()


def test_upload_rolls_back_db_record_on_storage_failure(client, monkeypatch):
    """Verify DB insert is rolled back if saving the PDF to disk fails."""
    def fail_store(_resume_id, _content):
        raise OSError("Simulated disk write failure")

    monkeypatch.setattr(office, "store_pdf_file", fail_store)
    pdf_bytes = b"%PDF-1.4\n%%EOF"
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("rollback.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 500
    assert "could not save" in response.json()["detail"].lower()

    with closing(db.get_connection()) as connection:
        count = connection.execute("SELECT COUNT(*) FROM resumes").fetchone()[0]
    assert count == 0


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/api/resume/analyze"),
        ("GET", "/api/resume/history"),
        ("GET", "/api/career/recommendations"),
        ("GET", "/api/career/skill-gaps"),
        ("GET", "/api/career/roadmap"),
    ],
)
def test_planned_api_routes_return_501(client, method, path):
    """Verify the five remaining DESIGN.md API routes return HTTP 501 stubs."""
    response = client.request(method, path)
    assert response.status_code == 501
    assert "not implemented yet" in response.json()["detail"].lower()
