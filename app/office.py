import re
from io import BytesIO
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from pydantic import BaseModel, Field
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from app import ai
from app.db import (
    delete_resume_record,
    get_uploaded_resume_text,
    save_uploaded_resume,
)

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
MAX_FILENAME_LENGTH = 255
PDF_MAGIC_BYTES = b"%PDF-"

TECHNICAL_SKILLS = (
    "Python",
    "JavaScript",
    "TypeScript",
    "Java",
    "C++",
    "C#",
    "SQL",
    "HTML",
    "CSS",
    "React",
    "Angular",
    "Vue",
    "Node.js",
    "FastAPI",
    "Django",
    "Flask",
    "Git",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "Google Cloud",
    "GCP",
    "MongoDB",
    "PostgreSQL",
    "MySQL",
    "Redis",
    "Linux",
    "REST API",
    "API",
    "Machine Learning",
    "TensorFlow",
    "PyTorch",
    "Pandas",
    "NumPy",
)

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


class ResumeAnalysisRequest(BaseModel):
    """Request body for uploaded resume analysis."""

    resume_id: int = Field(gt=0)


class ResumeScoreBreakdown(BaseModel):
    """Individual resume scoring categories."""

    technical_skills: int = Field(ge=0, le=100)
    projects: int = Field(ge=0, le=100)
    education: int = Field(ge=0, le=100)
    experience: int = Field(ge=0, le=100)
    structure: int = Field(ge=0, le=100)


class ResumeAnalysisResponse(BaseModel):
    """Structured AI resume analysis response."""

    status: str = "success"
    message: str
    resume_id: int = Field(gt=0)
    overall_score: int = Field(ge=0, le=100)
    score_breakdown: ResumeScoreBreakdown
    strengths: list[str]
    improvement_areas: list[str]

def sanitize_filename(raw_filename: str | None) -> str:
    """Strip directory paths and validate that the filename is a safe PDF name."""
    if not raw_filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing filename. Please select a PDF (.pdf) file.",
        )

    normalized = raw_filename.replace("\\", "/")
    filename = Path(normalized).name.strip()

    if not filename or filename in {".", ".."} or "\x00" in filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename. Please rename the file and try again.",
        )

    if len(filename) > MAX_FILENAME_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is too long. Maximum length is 255 characters.",
        )

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Please upload a PDF (.pdf) file.",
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
            detail="Unsupported file type. Please upload a PDF (.pdf) file.",
        )


def validate_pdf_content(content: bytes) -> None:
    """Verify uploaded PDF bytes are non-empty, within size limits, and start with %PDF-."""
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="File is too large. Maximum allowed size is 5 MB.",
        )

    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty. Please select a valid PDF file.",
        )

    if not content.startswith(PDF_MAGIC_BYTES):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file. Please upload a genuine PDF document.",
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


def extract_resume_text(content: bytes) -> str:
    """Extract readable text from a PDF or raise a clear processing error."""
    try:
        reader = PdfReader(BytesIO(content))

        if reader.is_encrypted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Password-protected PDFs are not supported. "
                    "Please upload an unlocked PDF."
                ),
            )

        text_parts = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    except (PyPdfError, ValueError, KeyError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not read this PDF. Please upload a valid, readable PDF.",
        ) from exc

    resume_text = "\n".join(text_parts).strip()

    if not resume_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "No readable text was found in this PDF. "
                "Please upload a text-based PDF."
            ),
        )

    return resume_text


def identify_technical_skills(resume_text: str) -> list[str]:
    """Return known technical skills found in the resume text."""
    identified_skills = []

    for skill in TECHNICAL_SKILLS:
        pattern = rf"(?<![A-Za-z0-9]){re.escape(skill)}(?![A-Za-z0-9])"

        if re.search(pattern, resume_text, flags=re.IGNORECASE):
            identified_skills.append(skill)

    return identified_skills


def extract_section_details(resume_text: str, section_name: str) -> list[str]:
    """Extract detail lines from an education or project section."""
    if section_name not in {"education", "projects"}:
        raise ValueError("Section name must be 'education' or 'projects'.")

    if section_name == "education":
        section_pattern = re.compile(
            r"^\s*(?:education|education details)\s*:?\s*(.*)$",
            flags=re.IGNORECASE,
        )
        fallback_pattern = re.compile(
            r"\b(?:bachelor|master|b\.?tech|m\.?tech|b\.?sc|m\.?sc|"
            r"b\.?e|m\.?e|university|college|degree|diploma)\b",
            flags=re.IGNORECASE,
        )
    else:
        section_pattern = re.compile(
            r"^\s*(?:projects?|project details|academic projects)\s*:?\s*(.*)$",
            flags=re.IGNORECASE,
        )
        fallback_pattern = re.compile(
            r"\b(?:project|developed|built|created)\b",
            flags=re.IGNORECASE,
        )

    next_section_pattern = re.compile(
        r"^\s*(?:education|education details|technical skills|skills|"
        r"projects?|project details|academic projects|experience|"
        r"work experience|professional experience|work history|"
        r"employment history|certifications?|summary|objective|achievements?)"
        r"\s*:?\s*.*$",
        flags=re.IGNORECASE,
    )

    lines = resume_text.splitlines()
    details = []
    in_section = False

    for line in lines:
        clean_line = line.strip()

        if not clean_line:
            continue

        section_match = section_pattern.match(clean_line)

        if section_match:
            in_section = True
            section_text = section_match.group(1).strip()

            if section_text:
                details.append(section_text)

            continue

        if in_section and next_section_pattern.match(clean_line):
            break

        if in_section:
            details.append(clean_line)

    if details:
        return details

    return [
        line.strip()
        for line in lines
        if line.strip() and fallback_pattern.search(line)
    ]


def identify_resume_information(resume_text: str) -> dict:
    """Identify basic technical skills, education and project details."""
    return {
        "technical_skills": identify_technical_skills(resume_text),
        "education_details": extract_section_details(resume_text, "education"),
        "project_details": extract_section_details(resume_text, "projects"),
    }


def analyze_resume(resume_text: str) -> dict:
    """Validate non-empty resume text and return a basic word count."""
    if not resume_text.strip():
        return {
            "status": "error",
            "message": "Resume text cannot be empty.",
        }

    return {
        "status": "success",
        "message": "Resume received successfully.",
        "word_count": len(resume_text.split()),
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

    resume_text = extract_resume_text(content)
    resume_id = save_uploaded_resume(filename, resume_text)

    try:
        store_pdf_file(resume_id, content)
    except OSError as exc:
        delete_resume_record(resume_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not save the uploaded file. Please try again.",
        ) from exc

    return UploadResponse(
        message="Resume uploaded successfully.",
        resume_id=resume_id,
        filename=filename,
        size_bytes=len(content),
    )


@router.post(
    "/api/resume/analyze",
    response_model=ResumeAnalysisResponse,
)
def analyze_uploaded_resume(
    data: ResumeAnalysisRequest,
) -> ResumeAnalysisResponse:
    """Generate AI analysis for a previously uploaded resume."""

    resume_text = get_uploaded_resume_text(data.resume_id)

    if resume_text is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found. Please upload the resume first.",
        )

    try:
        analysis = ai.analyze_resume_with_groq(resume_text)

    except ai.ResumeAnalysisError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Resume analysis failed. Please try again later.",
        ) from None

    return ResumeAnalysisResponse(
        message="Resume analyzed successfully.",
        resume_id=data.resume_id,
        **analysis,
    )


@router.get("/api/resume/history")
def get_resume_history() -> dict:
    """Placeholder endpoint for resume analysis history (scheduled for T13)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Resume history is not implemented yet. Scheduled for T13.",
    )


@router.get("/api/career/recommendations")
def get_career_recommendations() -> dict:
    """Placeholder endpoint for career role recommendations (scheduled for T12)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Career recommendations are not implemented yet. Scheduled for T12.",
    )


@router.get("/api/career/skill-gaps")
def get_skill_gaps() -> dict:
    """Placeholder endpoint for skill gap analysis (scheduled for T12)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Skill gap analysis is not implemented yet. Scheduled for T12.",
    )


@router.get("/api/career/roadmap")
def get_learning_roadmap() -> dict:
    """Placeholder endpoint for learning roadmap (scheduled for T12)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Learning roadmap is not implemented yet. Scheduled for T12.",
    )
