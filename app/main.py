from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.db import init_db
from app.office import router as office_router

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize the SQLite database when the application starts."""
    init_db()
    yield


app = FastAPI(title="CareerAI", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(office_router)


@app.get("/")
def home() -> dict:
    """Return the welcome message for the root API endpoint."""
    return {"message": "Welcome to CareerAI"}


@app.get("/api/health")
def health_check() -> dict:
    """Return a simple health status for the backend server."""
    return {"status": "ok"}
