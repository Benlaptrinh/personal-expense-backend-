import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import requests

from utils.api_client import API_BASE_URL
from utils.logger import FrontendLogger


def render() -> None:
    st.title("📁 Import / Export")
    FrontendLogger.info("Import/Export page loaded")

    token = st.session_state.get("access_token")
    if not token:
        FrontendLogger.warning("User not logged in - showing login prompt")
        st.info("Vui lòng đăng nhập để sử dụng tính năng import/export.")
        return

    FrontendLogger.debug("User is logged in", {"has_token": bool(token)})
    headers = {"Authorization": f"Bearer {token}"}

    st.subheader("Export CSV")
    if st.button("Tải xuống CSV"):
        FrontendLogger.info("Export CSV requested")
        try:
            export_url = f"{API_BASE_URL}/files/export/csv"
            FrontendLogger.api_request("GET", export_url, headers=headers)
            resp = requests.get(export_url, headers=headers, timeout=30)
            FrontendLogger.api_response("GET", export_url, resp.status_code)
            resp.raise_for_status()
            FrontendLogger.info("CSV export successful", {"size_bytes": len(resp.content)})
            st.download_button(
                "Download expenses.csv",
                data=resp.content,
                file_name="expenses.csv",
                mime="text/csv",
            )
        except Exception as exc:  # noqa: BLE001
            FrontendLogger.error("CSV export failed", error=exc)
            st.error(f"Lỗi khi export CSV: {exc}")

    st.subheader("Import CSV")
    uploaded = st.file_uploader("Chọn file CSV", type=["csv"])
    if uploaded is not None:
        FrontendLogger.info("CSV file uploaded", {"filename": uploaded.name, "size_bytes": len(uploaded.getvalue())})
        if st.button("Import"):
            FrontendLogger.info("Import CSV requested", {"filename": uploaded.name})
            try:
                files = {"file": (uploaded.name, uploaded.getvalue(), "text/csv")}
                import_url = f"{API_BASE_URL}/files/import/csv"
                FrontendLogger.api_request("POST", import_url, headers=headers, data={"filename": uploaded.name})
                resp = requests.post(import_url, headers=headers, files=files, timeout=60)
                FrontendLogger.api_response("POST", import_url, resp.status_code)
                resp.raise_for_status()
                data = resp.json()
                imported_count = data.get("imported", 0)
                FrontendLogger.info("CSV import successful", {"imported_count": imported_count})
                st.success(f"Đã import {imported_count} khoản chi tiêu.")
            except Exception as exc:  # noqa: BLE001
                FrontendLogger.error("CSV import failed", error=exc)
                st.error(f"Lỗi khi import CSV: {exc}")


if __name__ == "__main__":
    render()

