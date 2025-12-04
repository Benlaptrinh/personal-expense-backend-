import streamlit as st
import requests

from frontend.utils.api_client import API_BASE_URL


def render() -> None:
    st.title("📁 Import / Export")

    token = st.session_state.get("access_token")
    if not token:
        st.info("Vui lòng đăng nhập để sử dụng tính năng import/export.")
        return

    headers = {"Authorization": f"Bearer {token}"}

    st.subheader("Export CSV")
    if st.button("Tải xuống CSV"):
        try:
            resp = requests.get(f"{API_BASE_URL}/files/export/csv", headers=headers, timeout=30)
            resp.raise_for_status()
            st.download_button(
                "Download expenses.csv",
                data=resp.content,
                file_name="expenses.csv",
                mime="text/csv",
            )
        except Exception as exc:  # noqa: BLE001
            st.error(f"Lỗi khi export CSV: {exc}")

    st.subheader("Import CSV")
    uploaded = st.file_uploader("Chọn file CSV", type=["csv"])
    if uploaded is not None:
        if st.button("Import"):
            try:
                files = {"file": (uploaded.name, uploaded.getvalue(), "text/csv")}
                resp = requests.post(f"{API_BASE_URL}/files/import/csv", headers=headers, files=files, timeout=60)
                resp.raise_for_status()
                data = resp.json()
                st.success(f"Đã import {data.get('imported', 0)} khoản chi tiêu.")
            except Exception as exc:  # noqa: BLE001
                st.error(f"Lỗi khi import CSV: {exc}")


if __name__ == "__main__":
    render()

