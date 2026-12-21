def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to CareerAI"}


def test_analyze_resume(client):
    response = client.post(
        "/analyze",
        json={"resume_text": "Python developer with SQL skills"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["word_count"] == 5


def test_empty_resume(client):
    response = client.post(
        "/analyze",
        json={"resume_text": ""}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "error"
