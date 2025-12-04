import requests
import streamlit as st

from frontend.utils.api_client import API_BASE_URL


def render() -> None:
    st.title("⚙️ Settings & Account")

    # Nếu đã login thì hiển thị thông tin cơ bản
    token = st.session_state.get("access_token")
    if token:
        st.success("Bạn đã đăng nhập.")
        if st.button("Đăng xuất"):
            st.session_state.pop("access_token")
            st.rerun()
        return

    st.subheader("Đăng nhập")

    username = st.text_input("Username hoặc email")
    password = st.text_input("Mật khẩu", type="password")

    if st.button("Login"):
        try:
            # /v1/login dùng OAuth2PasswordRequestForm => gửi form-data
            resp = requests.post(
                f"{API_BASE_URL}/login",
                data={"username": username, "password": password},
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            st.session_state["access_token"] = data["access_token"]
            st.success("Đăng nhập thành công.")
            st.rerun()
        except Exception as exc:  # noqa: BLE001
            st.error(f"Đăng nhập thất bại: {exc}")


if __name__ == "__main__":
    render()