from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from pydantic import BaseModel, Field

from app.db import delete_resume_record, save_uploaded_resume

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
MAX_FILENAME_LENGTH = 255
PDF_MAGIC_BYTES = b"%PDF-"

router = APIRouter()


class AnalyzeRequest(BaseModel):
    """Request body for the legacy /analyze endpoint."""

    resume_text: str = Field(default="", max_length=20000)


class UploadResponse(BaseModel):
    """Response payload returned after a successful PDF resume upload."""

    status: str = Field(default="success")
    message: str
    resume_id: int = Field(gt=0)
    filename: str = Field(min_length=1, max_length=MAX_FILENAME_LENGTH)
    size_bytes: int = Field(gt=0, le=MAX_FILE_SIZE_BYTES)


def sanitize_filename(raw_filename: str | None) -> str:
    """Strip directory paths and validate that the filename is a safe PDF name."""
    if not raw_filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing filename. Please select a PDF (.pdf) file."
        )

    normalized = raw_filename.replace("\\", "/")
    filename = Path(normalized).name.strip()

    if not filename or filename in {".", ".."} or "\x00" in filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename. Please rename the file and try again."
        )

    if len(filename) > MAX_FILENAME_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is too long. Maximum length is 255 characters."
        )

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Please upload a PDF (.pdf) file."
        )

    return filename


def validate_pdf_mime_type(content_type: str | None) -> None:
    """Ensure the declared upload MIME type is application/pdf when provided."""
    if not content_type:
        return

    mime_type = content_type.split(";")[0].strip().lower()
    if mime_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Please upload a PDF (.pdf) file."
        )


def validate_pdf_content(content: bytes) -> None:
    """Verify uploaded PDF bytes are non-empty, within size limits, and start with %PDF-."""
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="File is too large. Maximum allowed size is 5 MB."
        )

    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty. Please select a valid PDF file."
        )

    if not content.startswith(PDF_MAGIC_BYTES):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file. Please upload a genuine PDF document."
        )


def store_pdf_file(resume_id: int, content: bytes) -> Path:
    """Write validated PDF bytes to uploads/{resume_id}.pdf inside UPLOAD_DIR."""
    upload_root = UPLOAD_DIR.resolve()
    upload_root.mkdir(parents=True, exist_ok=True)
    destination = (upload_root / f"{resume_id}.pdf").resolve()

    if upload_root not in destination.parents:
        raise OSError("Resolved upload destination is outside the upload directory.")

    destination.write_bytes(content)
    return destination


def analyze_resume(resume_text: str) -> dict:
    """Validate non-empty resume text and return a basic word count."""
    if not resume_text.strip():
        return {
            "status": "error",
            "message": "Resume text cannot be empty."
        }

    return {
        "status": "success",
        "message": "Resume received successfully.",
        "word_count": len(resume_text.split())
    }


@router.post("/analyze")
def analyze(data: AnalyzeRequest) -> dict:
    """Handle legacy text-based resume analysis requests."""
    return analyze_resume(data.resume_text)


@router.post(
    "/api/resume/upload",
    response_model=UploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_resume(resume: UploadFile = File(...)) -> UploadResponse:
    """Validate and securely store an uploaded PDF resume."""
    try:
        filename = sanitize_filename(resume.filename)
        validate_pdf_mime_type(resume.content_type)
        content = await resume.read(MAX_FILE_SIZE_BYTES + 1)
        validate_pdf_content(content)
    finally:
        await resume.close()

    resume_id = save_uploaded_resume(filename)

    try:
        store_pdf_file(resume_id, content)
    except OSError as exc:
        delete_resume_record(resume_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not save the uploaded file. Please try again."
        ) from exc

    return UploadResponse(
        message="Resume uploaded successfully.",
        resume_id=resume_id,
        filename=filename,
        size_bytes=len(content),
    )


@router.post("/api/resume/analyze")
def analyze_uploaded_resume() -> dict:
    """Placeholder endpoint for AI resume analysis (scheduled for T11)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Resume analysis is not implemented yet. Scheduled for T11."
    )


@router.get("/api/resume/history")
def get_resume_history() -> dict:
    """Placeholder endpoint for resume analysis history (scheduled for T13)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Resume history is not implemented yet. Scheduled for T13."
    )


@router.get("/api/career/recommendations")
def get_career_recommendations() -> dict:
    """Placeholder endpoint for career role recommendations (scheduled for T12)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Career recommendations are not implemented yet. Scheduled for T12."
    )


@router.get("/api/career/skill-gaps")
def get_skill_gaps() -> dict:
    """Placeholder endpoint for skill gap analysis (scheduled for T12)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Skill gap analysis is not implemented yet. Scheduled for T12."
    )


@router.get("/api/career/roadmap")
def get_learning_roadmap() -> dict:
    """Placeholder endpoint for learning roadmap (scheduled for T12)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Learning roadmap is not implemented yet. Scheduled for T12."
    )
