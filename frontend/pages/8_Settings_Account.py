import requests
import streamlit as st

from frontend.utils.api_client import API_BASE_URL
from frontend.utils.logger import FrontendLogger


def render() -> None:
    st.title("⚙️ Settings & Account")
    FrontendLogger.info("Settings & Account page loaded")

    # Nếu đã login thì hiển thị thông tin cơ bản
    token = st.session_state.get("access_token")
    if token:
        FrontendLogger.debug("User is logged in")
        st.success("Bạn đã đăng nhập.")
        if st.button("Đăng xuất"):
            FrontendLogger.info("User logging out")
            st.session_state.pop("access_token")
            st.rerun()
        return

    FrontendLogger.debug("User not logged in - showing login form")

    st.subheader("Đăng nhập")

    username = st.text_input("Username hoặc email")
    password = st.text_input("Mật khẩu", type="password")

    if st.button("Login"):
        FrontendLogger.info("Login attempt", {"username": username})
        try:
            # /api/v1/login dùng OAuth2PasswordRequestForm => gửi form-data
            login_url = f"{API_BASE_URL}/login"
            FrontendLogger.api_request("POST", login_url, data={"username": username, "password": "***"})

            resp = requests.post(
                login_url,
                data={"username": username, "password": password},
                timeout=30,
            )

            FrontendLogger.api_response("POST", login_url, resp.status_code)
            resp.raise_for_status()

            data = resp.json()
            st.session_state["access_token"] = data["access_token"]
            FrontendLogger.info("Login successful", {"username": username})
            st.success("Đăng nhập thành công.")
            st.rerun()
        except requests.exceptions.RequestException as exc:  # noqa: BLE001
            FrontendLogger.error("Login failed", error=exc, extra_data={"username": username})
            st.error(f"Đăng nhập thất bại: {exc}")
        except Exception as exc:  # noqa: BLE001
            FrontendLogger.error("Login failed with unexpected error", error=exc)
            st.error(f"Đăng nhập thất bại: {exc}")


if __name__ == "__main__":
    render()