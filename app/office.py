def analyze_resume(resume_text: str):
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