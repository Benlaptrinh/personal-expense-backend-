import os
import time
from datetime import date
from typing import Any, Optional

import httpx
import streamlit as st

from utils.logger import FrontendLogger

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")


def api_get(path: str, token: Optional[str] = None, params: Optional[dict[str, Any]] = None) -> Any:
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


def api_post_form(path: str, data: dict[str, Any], token: Optional[str] = None) -> Any:
    """Make POST request with form data (for login)."""
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    full_url = f"{API_BASE_URL}{path}"
    start_time = time.time()

    try:
        FrontendLogger.api_request("POST", full_url, headers=headers, data=data)

        with httpx.Client(base_url=API_BASE_URL, headers=headers, timeout=30.0) as client:
            response = client.post(path, data=data)
            duration_ms = (time.time() - start_time) * 1000

            try:
                response_data = response.json()
            except Exception:
                response_data = response.text[:200]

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


def api_get_bytes(path: str, token: Optional[str] = None, params: Optional[dict[str, Any]] = None) -> bytes:
    """Make GET request returning bytes (for file downloads)."""
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    full_url = f"{API_BASE_URL}{path}"
    start_time = time.time()

    try:
        FrontendLogger.api_request("GET", full_url, headers=headers, params=params)

        with httpx.Client(base_url=API_BASE_URL, headers=headers, timeout=60.0) as client:
            response = client.get(path, params=params)
            duration_ms = (time.time() - start_time) * 1000

            FrontendLogger.api_response(
                "GET", full_url, response.status_code, f"<{len(response.content)} bytes>", duration_ms
            )

            response.raise_for_status()
            return response.content

    except httpx.HTTPStatusError as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_response("GET", full_url, e.response.status_code, None, duration_ms)
        FrontendLogger.api_error("GET", full_url, e)
        raise
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        FrontendLogger.api_error("GET", full_url, e)
        raise


def api_post_file(path: str, file_content: bytes, filename: str, token: Optional[str] = None) -> Any:
    """Make POST request with file upload."""
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    full_url = f"{API_BASE_URL}{path}"
    start_time = time.time()

    try:
        # Determine content type based on file extension
        if filename.endswith(".xlsx") or filename.endswith(".xls"):
            content_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        else:
            content_type = "text/csv"

        files = {"file": (filename, file_content, content_type)}
        FrontendLogger.api_request("POST", full_url, headers=headers, data={"file": filename})

        with httpx.Client(base_url=API_BASE_URL, headers=headers, timeout=60.0) as client:
            response = client.post(path, files=files)
            duration_ms = (time.time() - start_time) * 1000

            try:
                response_data = response.json()
            except Exception:
                response_data = response.text[:200]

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


class ExpenseAPIClient:
    """API Client để giao tiếp với FastAPI Backend."""

    def __init__(self, base_url: str = None):
        """Initialize API client."""
        self.base_url = base_url or API_BASE_URL
        self._token = None

    @property
    def token(self) -> Optional[str]:
        """Get token from session state."""
        if self._token:
            return self._token
        return st.session_state.get("access_token")

    @token.setter
    def token(self, value: str):
        """Set token in session state."""
        self._token = value
        st.session_state["access_token"] = value

    def login(self, username: str, password: str) -> dict:
        """Login and get access token."""
        try:
            data = {
                "username": username,
                "password": password,
            }
            result = api_post_form("/login", data)
            if "access_token" in result:
                self.token = result["access_token"]
                st.session_state["user"] = result.get("user", {})
                return result
            raise Exception("No access token in response")
        except Exception as e:
            raise Exception(f"Login failed: {str(e)}")

    def logout(self) -> None:
        """Logout and clear session."""
        self.token = None
        if "user" in st.session_state:
            del st.session_state["user"]

    # Expenses
    def create_expense(self, data: dict) -> dict:
        """Create new expense."""
        return api_post("/expenses", data, token=self.token)

    def get_expenses(
        self, category_id: Optional[int] = None, start_date: Optional[date] = None, end_date: Optional[date] = None
    ) -> list[dict]:
        """Get list of expenses with optional filters."""
        params = {}
        if category_id:
            params["category_id"] = category_id
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        return api_get("/expenses", token=self.token, params=params)

    def get_expense(self, expense_id: int) -> dict:
        """Get single expense by ID."""
        return api_get(f"/expenses/{expense_id}", token=self.token)

    def update_expense(self, expense_id: int, data: dict) -> dict:
        """Update expense."""
        return api_put(f"/expenses/{expense_id}", data, token=self.token)

    def delete_expense(self, expense_id: int) -> bool:
        """Delete expense."""
        api_delete(f"/expenses/{expense_id}", token=self.token)
        return True

    # Categories
    def get_categories(self) -> list[dict]:
        """Get list of categories."""
        return api_get("/expenses/categories", token=self.token)

    def create_category(self, data: dict) -> dict:
        """Create new category."""
        return api_post("/expenses/categories", data, token=self.token)

    def update_category(self, category_id: int, data: dict) -> dict:
        """Update category."""
        return api_put(f"/expenses/categories/{category_id}", data, token=self.token)

    def delete_category(self, category_id: int) -> bool:
        """Delete category."""
        api_delete(f"/expenses/categories/{category_id}", token=self.token)
        return True

    # Statistics
    def get_stats_by_category(
        self, start_date: Optional[date] = None, end_date: Optional[date] = None
    ) -> list[dict]:
        """Get expense statistics by category."""
        params = {}
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        return api_get("/statistics/by-category", token=self.token, params=params)

    def get_monthly_report(self, year: Optional[int] = None, month: Optional[int] = None) -> dict:
        """Get monthly report."""
        params = {}
        if year:
            params["year"] = year
        if month:
            params["month"] = month
        return api_get("/statistics/monthly-report", token=self.token, params=params)

    def get_monthly_detail(self, year: int, month: int) -> dict:
        """Get detailed monthly summary."""
        return api_get(f"/statistics/monthly/{year}/{month}", token=self.token)

    def get_trend(self, start_date: Optional[date] = None, end_date: Optional[date] = None) -> list[dict]:
        """Get daily expense trend."""
        params = {}
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        return api_get("/statistics/trend", token=self.token, params=params)

    def get_total_expenses(
        self, start_date: Optional[date] = None, end_date: Optional[date] = None
    ) -> float:
        """Get total expenses."""
        params = {}
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        result = api_get("/statistics/total", token=self.token, params=params)
        return result.get("total", 0.0)

    def get_comparison(self, year: int, month: int) -> dict:
        """Get month comparison (current vs previous)."""
        params = {"year": year, "month": month}
        return api_get("/statistics/comparison", token=self.token, params=params)

    # Files
    def import_csv(self, file_content: bytes, filename: str = "expenses.csv") -> dict:
        """Import expenses from CSV file."""
        return api_post_file("/files/import/csv", file_content, filename, token=self.token)

    def import_excel(self, file_content: bytes, filename: str = "expenses.xlsx") -> dict:
        """Import expenses from Excel file."""
        return api_post_file("/files/import/excel", file_content, filename, token=self.token)

    def download_excel_template(self) -> bytes:
        """Download Excel template for importing expenses."""
        return api_get_bytes("/files/template/excel", token=self.token)

    def export_csv(
        self, start_date: Optional[date] = None, end_date: Optional[date] = None
    ) -> bytes:
        """Export expenses to CSV."""
        params = {}
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        return api_get_bytes("/files/export/csv", token=self.token, params=params)

    def export_excel(
        self, start_date: Optional[date] = None, end_date: Optional[date] = None
    ) -> bytes:
        """Export expenses to Excel."""
        params = {}
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        return api_get_bytes("/files/export/excel", token=self.token, params=params)

