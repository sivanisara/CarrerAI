import pytest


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


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/api/resume/upload"),
        ("POST", "/api/resume/analyze"),
        ("GET", "/api/resume/history"),
        ("GET", "/api/career/recommendations"),
        ("GET", "/api/career/skill-gaps"),
        ("GET", "/api/career/roadmap"),
    ],
)
def test_planned_api_routes_return_501(client, method, path):
    """Verify all six DESIGN.md API routes are registered as HTTP 501 stubs."""
    response = client.request(method, path)
    assert response.status_code == 501
    assert "not implemented yet" in response.json()["detail"].lower()
