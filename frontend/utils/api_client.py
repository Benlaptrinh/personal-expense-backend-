from typing import Any

import httpx

API_BASE_URL = "http://localhost:8000/v1"


def api_get(path: str, token: str | None = None, params: dict[str, Any] | None = None) -> Any:
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with httpx.Client(base_url=API_BASE_URL, headers=headers) as client:
        response = client.get(path, params=params)
        response.raise_for_status()
        return response.json()


def api_post(path: str, data: Any, token: str | None = None) -> Any:
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with httpx.Client(base_url=API_BASE_URL, headers=headers) as client:
        response = client.post(path, json=data)
        response.raise_for_status()
        return response.json()

