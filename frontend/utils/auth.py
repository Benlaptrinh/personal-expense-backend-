import json
import os
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple


AUTH_STATE_FILE = os.path.join(os.path.dirname(__file__), ".auth_state.json")


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def load_auth_state(max_age_hours: int = 8) -> Tuple[Optional[str], Optional[str]]:
    """
    Load access and refresh tokens from a local file if they are not too old.

    This is a simple persistence layer to keep the user logged in across
    Streamlit reloads / restarts on a single machine.
    """
    if not os.path.exists(AUTH_STATE_FILE):
        return None, None

    try:
        with open(AUTH_STATE_FILE, "r", encoding="utf-8") as f:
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
