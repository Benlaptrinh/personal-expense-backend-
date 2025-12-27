import json
import os
from datetime import UTC, datetime, timedelta
from functools import wraps
from typing import Optional

import streamlit as st

from utils.api_client import ExpenseAPIClient

AUTH_STATE_FILE = os.path.join(os.path.dirname(__file__), ".auth_state.json")


def _now_utc() -> datetime:
    return datetime.now(UTC)


def load_auth_state(max_age_hours: int = 8) -> tuple[Optional[str], Optional[str]]:
    """
    Load access and refresh tokens from a local file if they are not too old.

    This is a simple persistence layer to keep the user logged in across
    Streamlit reloads / restarts on a single machine.
    """
    if not os.path.exists(AUTH_STATE_FILE):
        return None, None

    try:
        with open(AUTH_STATE_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return None, None

    token: Optional[str] = data.get("access_token")
    refresh_token: Optional[str] = data.get("refresh_token")
    issued_at_str: Optional[str] = data.get("issued_at")

    if not token or not issued_at_str:
        return None, None

    try:
        issued_at = datetime.fromisoformat(issued_at_str)
    except ValueError:
        return None, None

    if _now_utc() - issued_at > timedelta(hours=max_age_hours):
        # Token considered too old; clear persisted state
        clear_auth_state()
        return None, None

    return token, refresh_token


def save_auth_state(access_token: str, refresh_token: Optional[str]) -> None:
    """Persist access and refresh tokens locally for later reuse."""
    data = {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "issued_at": _now_utc().isoformat(),
    }

    try:
        with open(AUTH_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        # Best-effort only; ignore persistence errors
        return


def clear_auth_state() -> None:
    """Remove any persisted authentication state."""
    try:
        if os.path.exists(AUTH_STATE_FILE):
            os.remove(AUTH_STATE_FILE)
    except Exception:
        return


def check_authentication() -> bool:
    """Check if user is logged in (has token in session_state)."""
    # Try to load from file if not in session
    if "access_token" not in st.session_state or not st.session_state.get("access_token"):
        token, _ = load_auth_state()
        if token:
            st.session_state["access_token"] = token
            return True
        return False
    return bool(st.session_state.get("access_token"))


def require_auth(func):
    """Decorator to protect pages, redirect to login if not authenticated."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        if not check_authentication():
            login_page()
            st.stop()
        return func(*args, **kwargs)

    return wrapper


def login_page():
    """Render login form."""
    st.title("🔐 Login")
    st.markdown("Please login to access the Personal Expense Manager")

    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Username or Email", placeholder="Enter your username or email")
        password = st.text_input("Password", type="password", placeholder="Enter your password")

        col1, col2 = st.columns([1, 1])
        with col1:
            submit = st.form_submit_button("Login", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("Clear", use_container_width=True):
                st.rerun()

    if submit:
        if not username or not password:
            st.error("Please enter both username and password")
            return

        try:
            api = ExpenseAPIClient()
            result = api.login(username, password)
            save_auth_state(result["access_token"], result.get("refresh_token"))
            st.success("✅ Login successful!")
            st.rerun()
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "Unauthorized" in error_msg:
                st.error("❌ Invalid username or password")
            else:
                st.error(f"❌ Login failed: {error_msg}")


def logout():
    """Clear session state and redirect."""
    clear_auth_state()
    if "access_token" in st.session_state:
        del st.session_state["access_token"]
    if "user" in st.session_state:
        del st.session_state["user"]
    st.rerun()
