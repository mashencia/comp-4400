import requests

BACKEND_URL = "http://localhost:8000/chat"


class BackendError(RuntimeError):
    """Raised when the API cannot provide a valid chat reply."""


def ask_backend(question: str) -> str:
    try:
        response = requests.post(
            BACKEND_URL,
            json={"message": question},
            timeout=120,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise BackendError(f"API request failed: {exc}") from exc
    except ValueError as exc:
        raise BackendError("API returned invalid JSON.") from exc

    reply = payload.get("reply") if isinstance(payload, dict) else None
    if not isinstance(reply, str) or not reply.strip():
        raise BackendError("API response did not contain a chat reply.")
    return reply.strip()