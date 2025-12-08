"""Logging utility for frontend debugging."""

import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import streamlit as st

# Configure Python logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger("frontend")


class FrontendLogger:
    """Logger for frontend that stores logs in Streamlit session state."""

    MAX_LOGS = 100  # Maximum number of logs to keep in session state

    @staticmethod
    def _get_logs() -> List[Dict[str, Any]]:
        """Get logs from session state."""
        if "frontend_logs" not in st.session_state:
            st.session_state["frontend_logs"] = []
        return st.session_state["frontend_logs"]

    @staticmethod
    def _add_log(
        level: str,
        message: str,
        extra_data: Optional[Dict[str, Any]] = None,
        error: Optional[Exception] = None,
    ) -> None:
        """Add a log entry to session state."""
        logs = FrontendLogger._get_logs()

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "message": message,
            "extra_data": extra_data or {},
        }

        if error:
            log_entry["error"] = {
                "type": type(error).__name__,
                "message": str(error),
                "traceback": str(error),
            }

        logs.append(log_entry)

        # Keep only the last MAX_LOGS entries
        if len(logs) > FrontendLogger.MAX_LOGS:
            logs.pop(0)

        # Also log to Python logger
        log_method = getattr(logger, level.lower(), logger.info)
        log_message = f"{message}"
        if extra_data:
            log_message += f" | Data: {json.dumps(extra_data, default=str)}"
        if error:
            log_message += f" | Error: {error}"
        log_method(log_message)

    @staticmethod
    def info(message: str, extra_data: Optional[dict[str, Any]] = None) -> None:
        """Log info message."""
        FrontendLogger._add_log("INFO", message, extra_data)

    @staticmethod
    def warning(message: str, extra_data: Optional[dict[str, Any]] = None) -> None:
        """Log warning message."""
        FrontendLogger._add_log("WARNING", message, extra_data)

    @staticmethod
    def error(message: str, error: Optional[Exception] = None, extra_data: Optional[dict[str, Any]] = None) -> None:
        """Log error message."""
        FrontendLogger._add_log("ERROR", message, extra_data, error)

    @staticmethod
    def debug(message: str, extra_data: Optional[dict[str, Any]] = None) -> None:
        """Log debug message."""
        FrontendLogger._add_log("DEBUG", message, extra_data)

    @staticmethod
    def api_request(method: str, url: str, headers: Optional[dict[str, str]] = None, params: Optional[dict] = None, data: Optional[Any] = None) -> None:
        """Log API request."""
        FrontendLogger.info(
            f"API Request: {method} {url}",
            {
                "method": method,
                "url": url,
                "headers": {k: v[:50] + "..." if len(v) > 50 else v for k, v in (headers or {}).items()},
                "params": params,
                "data": data,
            },
        )

    @staticmethod
    def api_response(method: str, url: str, status_code: int, response_data: Optional[Any] = None, duration_ms: Optional[float] = None) -> None:
        """Log API response."""
        level = "ERROR" if status_code >= 400 else "INFO"
        FrontendLogger._add_log(
            level,
            f"API Response: {method} {url} -> {status_code}",
            {
                "method": method,
                "url": url,
                "status_code": status_code,
                "response_data": response_data,
                "duration_ms": duration_ms,
            },
        )

    @staticmethod
    def api_error(method: str, url: str, error: Exception) -> None:
        """Log API error."""
        FrontendLogger.error(
            f"API Error: {method} {url}",
            error=error,
            extra_data={
                "method": method,
                "url": url,
            },
        )

    @staticmethod
    def clear_logs() -> None:
        """Clear all logs."""
        st.session_state["frontend_logs"] = []

    @staticmethod
    def get_logs() -> List[Dict[str, Any]]:
        """Get all logs."""
        return FrontendLogger._get_logs()


def render_debug_panel() -> None:
    """Render debug panel in Streamlit sidebar."""
    with st.sidebar.expander("🐛 Debug Logs", expanded=False):
        logs = FrontendLogger.get_logs()

        if not logs:
            st.info("Chưa có logs nào.")
            return

        # Filter options
        filter_level = st.selectbox("Filter by level", ["ALL", "DEBUG", "INFO", "WARNING", "ERROR"], key="log_filter")

        # Clear logs button
        if st.button("🗑️ Clear Logs", key="clear_logs"):
            FrontendLogger.clear_logs()
            st.rerun()

        # Show logs (most recent first)
        filtered_logs = logs if filter_level == "ALL" else [log for log in logs if log["level"] == filter_level]

        # Display logs in reverse order (newest first)
        logs_to_show = list(reversed(filtered_logs[-20:]))  # Show last 20 logs
        for idx, log in enumerate(logs_to_show):
            level = log["level"]
            timestamp = log["timestamp"]
            message = log["message"]

            # Color coding
            if level == "ERROR":
                st.error(f"**{timestamp}** [{level}] {message}")
            elif level == "WARNING":
                st.warning(f"**{timestamp}** [{level}] {message}")
            elif level == "DEBUG":
                st.text(f"**{timestamp}** [{level}] {message}")
            else:
                st.info(f"**{timestamp}** [{level}] {message}")

            # Show extra data if available
            if log.get("extra_data"):
                # Use index-based label to ensure uniqueness since key parameter is not supported
                with st.expander(f"Details ({idx})"):
                    st.json(log["extra_data"])

            # Show error if available
            if log.get("error"):
                st.error(f"Error: {log['error']['type']}: {log['error']['message']}")

        # Show total count
        st.caption(f"Total logs: {len(logs)} | Showing: {len(filtered_logs)}")
