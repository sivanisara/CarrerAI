
from contextlib import closing
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent.parent / "careerai.db"


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection configured to return row objects."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """Create the core database tables if they do not already exist."""
    with closing(get_connection()) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                resume_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()


def save_uploaded_resume(filename: str, resume_text: str) -> int:
    """Insert an uploaded resume with extracted text and return its ID."""
    with closing(get_connection()) as connection:
        cursor = connection.execute(
            "INSERT INTO resumes (filename, resume_text) VALUES (?, ?)",
            (filename, resume_text),
        )
        connection.commit()
        return int(cursor.lastrowid)


def get_uploaded_resume_text(resume_id: int) -> str | None:
    """Retrieve extracted resume text by its ID."""
    with closing(get_connection()) as connection:
        row = connection.execute(
            "SELECT resume_text FROM resumes WHERE id = ?",
            (resume_id,),
        ).fetchone()

    if row is None:
        return None

    return row["resume_text"]


def delete_resume_record(resume_id: int) -> None:
    """Delete a resume metadata record by ID (used for rollback on failure)."""
    with closing(get_connection()) as connection:
        connection.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))
        connection.commit()
