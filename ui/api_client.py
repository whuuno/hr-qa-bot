import os

import httpx

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


class ApiError(Exception):
    """A problem talking to the backend, with a message safe to show the user."""


def send_chat(query: str, history: list[dict], profile: dict) -> dict:
    payload = {"query": query, "history": history, "profile": profile}
    try:
        r = httpx.post(f"{API_URL}/chat", json=payload, timeout=120)
        r.raise_for_status()
        return r.json()
    except httpx.ConnectError:
        raise ApiError(f"Cannot reach the API at {API_URL}. Is uvicorn running?")
    except httpx.TimeoutException:
        raise ApiError("The API took too long to respond. Please try again.")
    except httpx.HTTPStatusError as e:
        raise ApiError(f"API error {e.response.status_code}: {e.response.text[:200]}")
    except httpx.HTTPError as e:
        raise ApiError(f"Request failed: {e}")


def is_healthy() -> bool:
    try:
        return httpx.get(f"{API_URL}/health", timeout=2).status_code == 200
    except httpx.HTTPError:
        return False
