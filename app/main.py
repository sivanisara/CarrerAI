from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.db import init_db
from app.office import analyze_resume

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="CareerAI")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def home():
    return {"message": "Welcome to CareerAI"}

@app.post("/analyze")
def analyze(data: dict):
    resume_text = data.get("resume_text", "")
    return analyze_resume(resume_text)