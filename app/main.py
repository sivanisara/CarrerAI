from fastapi import FastAPI
from app.db import init_db
from app.office import analyze_resume

app = FastAPI(title="CareerAI")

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