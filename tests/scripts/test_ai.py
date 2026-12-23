from types import SimpleNamespace

import httpx
import pytest
from groq import APIConnectionError, AuthenticationError, GroqError

from app import ai


class FakeGroq:
    """Minimal Groq client used to verify connectivity requests."""

    def __init__(self, *, api_key):
        self.api_key = api_key
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(create=self.create_completion)
        )

    def create_completion(self, **_kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content="OK")
                )
            ]
        )


def test_check_groq_connectivity_returns_response(monkeypatch):
    """Verify a successful Groq response is returned without exposing the key."""
    monkeypatch.setattr(ai, "load_dotenv", lambda: None)
    monkeypatch.setenv("GROQ_API_KEY", "test-secret")
    monkeypatch.setattr(ai, "Groq", FakeGroq)

    assert ai.check_groq_connectivity() == "OK"


def test_check_groq_connectivity_requires_api_key(monkeypatch):
    """Verify a missing API key produces a controlled error."""
    monkeypatch.setattr(ai, "load_dotenv", lambda: None)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(ai.GroqConnectivityError, match="not configured"):
        ai.check_groq_connectivity()


def test_check_groq_connectivity_handles_invalid_credentials(monkeypatch):
    """Verify authentication failures become controlled errors."""
    monkeypatch.setattr(ai, "load_dotenv", lambda: None)
    monkeypatch.setenv("GROQ_API_KEY", "invalid-secret")

    request = httpx.Request("POST", "https://api.groq.com")
    response = httpx.Response(401, request=request)

    def fail_client(*, api_key):
        raise AuthenticationError(
            "Invalid API key",
            response=response,
            body=None,
        )

    monkeypatch.setattr(ai, "Groq", fail_client)

    with pytest.raises(ai.GroqConnectivityError, match="authentication failed"):
        ai.check_groq_connectivity()


def test_check_groq_connectivity_handles_connection_failure(monkeypatch):
    """Verify connection failures become controlled errors."""
    monkeypatch.setattr(ai, "load_dotenv", lambda: None)
    monkeypatch.setenv("GROQ_API_KEY", "test-secret")

    request = httpx.Request("POST", "https://api.groq.com")

    def fail_client(*, api_key):
        raise APIConnectionError(
            message="Connection failed",
            request=request,
        )

    monkeypatch.setattr(ai, "Groq", fail_client)

    with pytest.raises(ai.GroqConnectivityError, match="Could not connect"):
        ai.check_groq_connectivity()


def test_check_groq_connectivity_handles_api_error(monkeypatch):
    """Verify generic Groq API errors become controlled errors."""
    monkeypatch.setattr(ai, "load_dotenv", lambda: None)
    monkeypatch.setenv("GROQ_API_KEY", "test-secret")

    def fail_client(*, api_key):
        raise GroqError("API failure")

    monkeypatch.setattr(ai, "Groq", fail_client)

    with pytest.raises(ai.GroqConnectivityError, match="request failed"):
        ai.check_groq_connectivity()


def test_check_groq_connectivity_handles_empty_response(monkeypatch):
    """Verify empty Groq responses produce a safe controlled error."""
    fake_key = "fake-empty-response-key"

    class EmptyResponseGroq:
        def __init__(self, *, api_key):
            assert api_key == fake_key
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=self.create_completion)
            )

        def create_completion(self, **_kwargs):
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(content="")
                    )
                ]
            )

    monkeypatch.setattr(ai, "load_dotenv", lambda: None)
    monkeypatch.setenv("GROQ_API_KEY", fake_key)
    monkeypatch.setattr(ai, "Groq", EmptyResponseGroq)

    with pytest.raises(ai.GroqConnectivityError) as exc_info:
        ai.check_groq_connectivity()

    assert "empty response" in str(exc_info.value).lower()
    assert fake_key not in str(exc_info.value)


def test_check_groq_connectivity_does_not_expose_api_key(monkeypatch):
    """Verify API errors never expose the configured API key."""
    fake_key = "fake-authentication-key"

    def fail_client(*, api_key):
        assert api_key == fake_key
        raise GroqError("API failure")

    monkeypatch.setattr(ai, "load_dotenv", lambda: None)
    monkeypatch.setenv("GROQ_API_KEY", fake_key)
    monkeypatch.setattr(ai, "Groq", fail_client)

    with pytest.raises(ai.GroqConnectivityError) as exc_info:
        ai.check_groq_connectivity()

    assert fake_key not in str(exc_info.value)
