import time
from typing import Any, Dict, Optional

import httpx

from frontend.utils.logger import FrontendLogger

API_BASE_URL = "http://localhost:8000/api/v1"


def api_get(path: str, token: Optional[str] = None, params: Optional[Dict[str, Any]] = None) -> Any:
    """Make GET request to API with logging."""
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    full_url = f"{API_BASE_URL}{path}"
    start_time = time.time()

    try:
        FrontendLogger.api_request("GET", full_url, headers=headers, params=params)

        with httpx.Client(base_url=API_BASE_URL, headers=headers, timeout=30.0) as client:
            response = client.get(path, params=params)
            duration_ms = (time.time() - start_time) * 1000

            # Log response
            try:
                response_data = response.json()
            except Exception:
                response_data = response.text[:200]  # First 200 chars if not JSON

            FrontendLogger.api_response("GET", full_url, response.status_code, response_data, duration_ms)

            response.raise_for_status()
            return response.json()

    except httpx.HTTPStatusError as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_response("GET", full_url, e.response.status_code, None, duration_ms)
        FrontendLogger.api_error("GET", full_url, e)
        raise
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_error("GET", full_url, e)
        raise


def api_post(path: str, data: Any, token: Optional[str] = None) -> Any:
    """Make POST request to API with logging."""
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    full_url = f"{API_BASE_URL}{path}"
    start_time = time.time()

    try:
        FrontendLogger.api_request("POST", full_url, headers=headers, data=data)

        with httpx.Client(base_url=API_BASE_URL, headers=headers, timeout=30.0) as client:
            response = client.post(path, json=data)
            duration_ms = (time.time() - start_time) * 1000

            # Log response
            try:
                response_data = response.json()
            except Exception:
                response_data = response.text[:200]  # First 200 chars if not JSON

            FrontendLogger.api_response("POST", full_url, response.status_code, response_data, duration_ms)

            response.raise_for_status()
            return response.json()

    except httpx.HTTPStatusError as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_response("POST", full_url, e.response.status_code, None, duration_ms)
        FrontendLogger.api_error("POST", full_url, e)
        raise
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_error("POST", full_url, e)
        raise


def api_put(path: str, data: Any, token: Optional[str] = None) -> Any:
    """Make PUT request to API with logging."""
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    full_url = f"{API_BASE_URL}{path}"
    start_time = time.time()

    try:
        FrontendLogger.api_request("PUT", full_url, headers=headers, data=data)

        with httpx.Client(base_url=API_BASE_URL, headers=headers, timeout=30.0) as client:
            response = client.put(path, json=data)
            duration_ms = (time.time() - start_time) * 1000

            # Log response
            try:
                response_data = response.json()
            except Exception:
                response_data = response.text[:200]  # First 200 chars if not JSON

            FrontendLogger.api_response("PUT", full_url, response.status_code, response_data, duration_ms)

            response.raise_for_status()
            return response.json()

    except httpx.HTTPStatusError as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_response("PUT", full_url, e.response.status_code, None, duration_ms)
        FrontendLogger.api_error("PUT", full_url, e)
        raise
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_error("PUT", full_url, e)
        raise


def api_delete(path: str, token: Optional[str] = None) -> None:
    """Make DELETE request to API with logging."""
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    full_url = f"{API_BASE_URL}{path}"
    start_time = time.time()

    try:
        FrontendLogger.api_request("DELETE", full_url, headers=headers)

        with httpx.Client(base_url=API_BASE_URL, headers=headers, timeout=30.0) as client:
            response = client.delete(path)
            duration_ms = (time.time() - start_time) * 1000

            # Log response
            try:
                response_data = response.json()
            except Exception:
                response_data = response.text[:200] if response.text else None

            FrontendLogger.api_response("DELETE", full_url, response.status_code, response_data, duration_ms)

            response.raise_for_status()

    except httpx.HTTPStatusError as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_response("DELETE", full_url, e.response.status_code, None, duration_ms)
        FrontendLogger.api_error("DELETE", full_url, e)
        raise
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_error("DELETE", full_url, e)
        raise

