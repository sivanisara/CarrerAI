from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter()


class AnalyzeRequest(BaseModel):
    """Request body for the legacy /analyze endpoint."""

    resume_text: str = Field(default="", max_length=20000)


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


@router.post("/api/resume/upload")
def upload_resume() -> dict:
    """Placeholder endpoint for PDF resume upload (scheduled for T8)."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Resume upload is not implemented yet. Scheduled for T8."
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
