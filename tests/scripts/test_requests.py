from contextlib import closing
from io import BytesIO

import pytest
from fastapi import HTTPException
from pypdf import PdfWriter
from pypdf.errors import LimitReachedError
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app import db, office


def create_pdf(text="", password=None):
    """Generate a valid PDF containing the supplied text."""
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    stream = DecodedStreamObject()

    if text:
        commands = ["BT", "/F1 12 Tf", "72 720 Td"]
        for line in text.splitlines():
            escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            commands.append(f"({escaped}) Tj")
            commands.append("0 -18 Td")
        commands.append("ET")
        stream.set_data((" ".join(commands)).encode("ascii"))
    else:
        stream.set_data(b"")

    page.replace_contents(stream)
    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({
            NameObject("/F1"): font,
        }),
    })

    if password:
        writer.encrypt(password)

    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def assert_no_resume_artifacts():
    """Verify rejected PDFs created neither database nor upload artifacts."""
    with closing(db.get_connection()) as connection:
        count = connection.execute("SELECT COUNT(*) FROM resumes").fetchone()[0]
    assert count == 0
    assert not office.UPLOAD_DIR.exists() or not any(office.UPLOAD_DIR.iterdir())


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
    resume_text = (
        "Technical Skills\nPython SQL\n"
        "Education\nB.Tech in Computer Science, Example University\n"
        "Projects\nResume Analyzer - Python and SQL"
    )
    pdf_bytes = create_pdf(resume_text)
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
    assert set(data) == {
        "status",
        "message",
        "resume_id",
        "filename",
        "size_bytes",
    }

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
    assert row["resume_text"] == resume_text


def test_identify_resume_information():
    """Verify basic skills, education and project details are identified directly."""
    resume_text = (
        "Technical Skills\nPython SQL\n"
        "Education\nB.Tech in Computer Science, Example University\n"
        "Projects\nResume Analyzer - Python and SQL"
    )

    assert office.identify_technical_skills(resume_text) == ["Python", "SQL"]
    assert office.extract_section_details(resume_text, "education") == [
        "B.Tech in Computer Science, Example University"
    ]
    assert office.extract_section_details(resume_text, "projects") == [
        "Resume Analyzer - Python and SQL"
    ]
    assert office.identify_resume_information(resume_text) == {
        "technical_skills": ["Python", "SQL"],
        "education_details": [
            "B.Tech in Computer Science, Example University"
        ],
        "project_details": ["Resume Analyzer - Python and SQL"],
    }


def test_extract_resume_text_handles_limit_reached_error(monkeypatch):
    """Verify pypdf limit errors become controlled HTTP 400 responses."""
    def fail_pdf_read(_content):
        raise LimitReachedError("Malformed PDF loop")

    monkeypatch.setattr(office, "PdfReader", fail_pdf_read)

    with pytest.raises(HTTPException) as exc_info:
        office.extract_resume_text(b"%PDF-1.4")

    assert exc_info.value.status_code == 400
    assert "could not read" in exc_info.value.detail.lower()


def test_extract_section_details_validates_section_name():
    """Verify unsupported section names are rejected."""
    with pytest.raises(ValueError):
        office.extract_section_details("Education\nB.Tech", "invalid")


@pytest.mark.parametrize(
    "heading",
    ["Professional Experience", "Work History", "Employment History"],
)
def test_extract_section_details_stops_at_experience_heading(heading):
    """Verify common experience headings end education details."""
    resume_text = f"Education\nB.Tech\n{heading}\nSoftware Engineer"

    assert office.extract_section_details(resume_text, "education") == ["B.Tech"]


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


def test_upload_corrupted_pdf_returns_400(client):
    """Verify a PDF with a valid header but unreadable structure is rejected."""
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("corrupted.pdf", b"%PDF-1.4\n%%EOF", "application/pdf")},
    )

    assert response.status_code == 400
    assert "could not read" in response.json()["detail"].lower()

    with closing(db.get_connection()) as connection:
        count = connection.execute("SELECT COUNT(*) FROM resumes").fetchone()[0]
    assert count == 0


def test_upload_password_protected_pdf_returns_400(client):
    """Verify password-protected PDFs are rejected without attempting decryption."""
    pdf_bytes = create_pdf("Python developer", password="secret")
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("protected.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 400
    assert "password-protected" in response.json()["detail"].lower()
    assert_no_resume_artifacts()


def test_upload_text_empty_pdf_returns_400(client):
    """Verify a valid PDF without extractable text is rejected."""
    pdf_bytes = create_pdf()
    response = client.post(
        "/api/resume/upload",
        files={"resume": ("empty_text.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 400
    assert "no readable text" in response.json()["detail"].lower()
    assert_no_resume_artifacts()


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
    pdf_bytes = create_pdf("Python developer")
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
    pdf_bytes = create_pdf("Python developer")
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
        ("GET", "/api/resume/history"),
        ("GET", "/api/career/recommendations"),
        ("GET", "/api/career/skill-gaps"),
        ("GET", "/api/career/roadmap"),
    ],
)
def test_planned_api_routes_return_501(client, method, path):
    """Verify the four remaining DESIGN.md API routes return HTTP 501 stubs."""
    response = client.request(method, path)
    assert response.status_code == 501
    assert "not implemented yet" in response.json()["detail"].lower()

def upload_resume_for_analysis(client):
    """Upload a sample resume and return its ID."""
    pdf_bytes = create_pdf(
        "Technical Skills\nPython SQL\n"
        "Education\nB.Tech Computer Science\n"
        "Projects\nResume Analyzer"
    )

    response = client.post(
        "/api/resume/upload",
        files={
            "resume": (
                "analysis_resume.pdf",
                pdf_bytes,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201
    return response.json()["resume_id"]


def test_analyze_uploaded_resume_success(client, monkeypatch):
    """Verify uploaded resume receives structured AI analysis."""
    resume_id = upload_resume_for_analysis(client)

    expected_analysis = {
        "overall_score": 85,
        "score_breakdown": {
            "technical_skills": 90,
            "projects": 85,
            "education": 80,
            "experience": 75,
            "structure": 95,
        },
        "strengths": ["Python and SQL skills are listed."],
        "improvement_areas": ["Add more project details."],
    }

    def fake_analysis(resume_text):
        assert "Python" in resume_text
        return expected_analysis

    monkeypatch.setattr(
        office.ai,
        "analyze_resume_with_groq",
        fake_analysis,
    )

    response = client.post(
        "/api/resume/analyze",
        json={"resume_id": resume_id},
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "success",
        "message": "Resume analyzed successfully.",
        "resume_id": resume_id,
        **expected_analysis,
    }


def test_analyze_uploaded_resume_not_found(client):
    """Verify an unknown resume ID returns HTTP 404."""
    response = client.post(
        "/api/resume/analyze",
        json={"resume_id": 999},
    )

    assert response.status_code == 404
    assert "resume not found" in response.json()["detail"].lower()


@pytest.mark.parametrize("resume_id", [0, -1])
def test_analyze_uploaded_resume_invalid_id(client, resume_id):
    """Verify invalid resume IDs return HTTP 422."""
    response = client.post(
        "/api/resume/analyze",
        json={"resume_id": resume_id},
    )

    assert response.status_code == 422


def test_analyze_uploaded_resume_missing_id(client):
    """Verify a missing resume ID returns HTTP 422."""
    response = client.post(
        "/api/resume/analyze",
        json={},
    )

    assert response.status_code == 422


def test_analyze_uploaded_resume_ai_failure(client, monkeypatch):
    """Verify AI errors return a controlled HTTP 502 response."""
    resume_id = upload_resume_for_analysis(client)

    def fail_analysis(_resume_text):
        raise office.ai.ResumeAnalysisError("Private internal error")

    monkeypatch.setattr(
        office.ai,
        "analyze_resume_with_groq",
        fail_analysis,
    )

    response = client.post(
        "/api/resume/analyze",
        json={"resume_id": resume_id},
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Resume analysis failed. Please try again later."
    )
    assert "Private internal error" not in response.text
