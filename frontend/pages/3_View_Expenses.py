from datetime import date

import pandas as pd
import streamlit as st

from frontend.utils.api_client import api_get


def render() -> None:
    st.title("📄 View / Edit Expenses")

    token = st.session_state.get("access_token")
    if not token:
        st.info("Vui lòng đăng nhập để xem danh sách chi tiêu.")
        return

    col1, col2 = st.columns(2)
    with col1:
        start_date: date | None = st.date_input("Từ ngày", value=None)
    with col2:
        end_date: date | None = st.date_input("Đến ngày", value=None)

    params: dict[str, str] = {}
    if start_date:
        params["start_date"] = start_date.isoformat()
    if end_date:
        params["end_date"] = end_date.isoformat()

    try:
        data = api_get("/expenses", token=token, params=params)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Lỗi tải danh sách chi tiêu: {exc}")
        return

    if not data:
        st.info("Chưa có khoản chi tiêu nào.")
        return

    df = pd.DataFrame(data)
    st.dataframe(df)


if __name__ == "__main__":
    render()

