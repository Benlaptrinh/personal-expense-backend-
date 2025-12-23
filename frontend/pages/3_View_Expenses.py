import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date
from typing import Optional

import pandas as pd
import streamlit as st

from utils.api_client import api_get
from utils.logger import FrontendLogger


def render() -> None:
    st.title("📄 View / Edit Expenses")
    FrontendLogger.info("View Expenses page loaded")

    token = st.session_state.get("access_token")
    if not token:
        FrontendLogger.warning("User not logged in - showing login prompt")
        st.info("Vui lòng đăng nhập để xem danh sách chi tiêu.")
        return

    FrontendLogger.debug("User is logged in", {"has_token": bool(token)})

    col1, col2 = st.columns(2)
    with col1:
        start_date: Optional[date] = st.date_input("Từ ngày", value=None)
    with col2:
        end_date: Optional[date] = st.date_input("Đến ngày", value=None)

    params: dict[str, str] = {}
    if start_date:
        params["start_date"] = start_date.isoformat()
    if end_date:
        params["end_date"] = end_date.isoformat()

    FrontendLogger.info("Loading expenses from backend", {"params": params})

    try:
        data = api_get("/expenses", token=token, params=params)
        FrontendLogger.info("Expenses loaded successfully", {"count": len(data) if data else 0})
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load expenses", error=exc)
        st.error(f"Lỗi tải danh sách chi tiêu: {exc}")
        return

    if not data:
        FrontendLogger.info("No expenses found")
        st.info("Chưa có khoản chi tiêu nào.")
        return

    df = pd.DataFrame(data)
    st.dataframe(df)


if __name__ == "__main__":
    render()

