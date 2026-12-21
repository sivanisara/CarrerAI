---
name: careerai-conventions
description: Coding conventions for the CareerAI backend, tests and frontend JavaScript. Use this when writing or changing Python in app/, tests in tests/, or JavaScript in static/.
---

# CareerAI Coding Conventions

## Python (FastAPI)
- Keep resume-analysis routes in app/office.py and app setup in app/main.py.
- Validate request bodies with Pydantic models and Field limits.
- Keep database code only in app/db.py.
- Always use ? placeholders in SQL queries.
- Read secrets with os.getenv("GROQ_API_KEY"); never hardcode or print API keys.
- Use short functions with a one-line docstring.
- Keep code simple and beginner-friendly.

## Tests
- Write or update a pytest test for every backend change.
- Name tests with test_.
- Use the shared pytest client fixture in the existing conftest.py.
- Use a temporary database for tests so real user data is not affected.
- Run python -m pytest -v after changes.

## JavaScript
- Use plain JavaScript; no extra libraries unless approved by the project.
- Use const and let, never var.
- Display user-provided text with textContent, never innerHTML.
- Keep API requests in a shared api() helper in static/app.js.

## Git
- Work on one task at a time.
- Review git diff before committing.
- Use one commit per task where practical.
- Use descriptive messages, e.g. T5: build resume analysis form.