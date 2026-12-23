import os

from dotenv import load_dotenv
from groq import (
    APIConnectionError,
    AuthenticationError,
    Groq,
    GroqError,
)

GROQ_MODEL = "openai/gpt-oss-20b"

class GroqConnectivityError(RuntimeError):
    """Controlled error raised when Groq connectivity fails."""


def check_groq_connectivity() -> str:
    """Send a minimal request to Groq and return its text response."""
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise GroqConnectivityError(
            "GROQ_API_KEY is not configured. Set it in the environment or .env."
        )

    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": "Reply with OK.",
                }
            ],
            max_completion_tokens=128,
            include_reasoning=False,
        )
        content = response.choices[0].message.content
    except AuthenticationError:
        raise GroqConnectivityError(
            "Groq authentication failed. Check GROQ_API_KEY."
        ) from None
    except APIConnectionError:
        raise GroqConnectivityError(
            "Could not connect to the Groq API."
        ) from None
    except GroqError:
        raise GroqConnectivityError(
            "The Groq API request failed."
        ) from None

    if not content or not content.strip():
        raise GroqConnectivityError(
            "The Groq API returned an empty response."
        )
    return content.strip()
