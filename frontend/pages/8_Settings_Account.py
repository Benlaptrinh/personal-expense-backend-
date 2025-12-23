import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
import streamlit as st

from utils.api_client import API_BASE_URL
from utils.auth import clear_auth_state, load_auth_state, save_auth_state
from utils.logger import FrontendLogger


def render() -> None:
    st.title("⚙️ Settings & Account")
    FrontendLogger.info("Settings & Account page loaded")

    # Thử nạp lại token đã lưu (giữ đăng nhập nhiều giờ)
    if "access_token" not in st.session_state:
        persisted_access_token, persisted_refresh_token = load_auth_state(
            max_age_hours=8
        )
        if persisted_access_token:
            st.session_state["access_token"] = persisted_access_token
            if persisted_refresh_token:
                st.session_state["refresh_token"] = persisted_refresh_token
            FrontendLogger.info("Restored authentication from persisted state")

    # Nếu đã login thì hiển thị thông tin cơ bản
    token = st.session_state.get("access_token")
    if token:
        FrontendLogger.debug("User is logged in")
        st.success("Bạn đã đăng nhập.")
        if st.button("Đăng xuất"):
            FrontendLogger.info("User logging out")
            try:
                logout_url = f"{API_BASE_URL}/logout"
                headers = {"Authorization": f"Bearer {token}"}
                cookies: dict[str, str] = {}

                refresh_token = st.session_state.get("refresh_token")
                if refresh_token:
                    cookies["refresh_token"] = refresh_token

                FrontendLogger.api_request(
                    "POST", logout_url, headers=headers, data=None
                )
                resp = requests.post(
                    logout_url, headers=headers, cookies=cookies, timeout=30
                )
                FrontendLogger.api_response("POST", logout_url, resp.status_code)
                resp.raise_for_status()

                # Xoá token ở frontend sau khi logout thành công
                st.session_state.pop("access_token", None)
                st.session_state.pop("refresh_token", None)
                clear_auth_state()
                FrontendLogger.info("Logout successful")
                st.success("Đăng xuất thành công.")
                st.rerun()
            except requests.exceptions.RequestException as exc:  # noqa: BLE001
                FrontendLogger.error("Logout failed", error=exc)
                st.error(f"Đăng xuất thất bại: {exc}")
        return

    FrontendLogger.debug("User not logged in - showing login form")

    # --- Đăng nhập ---
    st.subheader("Đăng nhập")

    username = st.text_input("Username hoặc email")
    password = st.text_input("Mật khẩu", type="password")

    if st.button("Login"):
        FrontendLogger.info("Login attempt", {"username": username})
        try:
            # /api/v1/login dùng OAuth2PasswordRequestForm => gửi form-data
            login_url = f"{API_BASE_URL}/login"
            FrontendLogger.api_request(
                "POST", login_url, data={"username": username, "password": "***"}
            )

            resp = requests.post(
                login_url,
                data={"username": username, "password": password},
                timeout=30,
            )

            FrontendLogger.api_response("POST", login_url, resp.status_code)
            resp.raise_for_status()

            data = resp.json()
            # Lưu access_token để gọi API bảo mật
            st.session_state["access_token"] = data["access_token"]
            # Lưu refresh_token từ cookie để dùng cho logout / refresh sau này
            refresh_token = resp.cookies.get("refresh_token")
            if refresh_token:
                st.session_state["refresh_token"] = refresh_token

            # Persist token để giữ đăng nhập qua reload / restart
            save_auth_state(
                access_token=data["access_token"], refresh_token=refresh_token
            )

            FrontendLogger.info("Login successful", {"username": username})
            st.success("Đăng nhập thành công.")
            st.rerun()
        except requests.exceptions.RequestException as exc:  # noqa: BLE001
            FrontendLogger.error(
                "Login failed", error=exc, extra_data={"username": username}
            )
            st.error(f"Đăng nhập thất bại: {exc}")
        except Exception as exc:  # noqa: BLE001
            FrontendLogger.error("Login failed with unexpected error", error=exc)
            st.error(f"Đăng nhập thất bại: {exc}")

    st.markdown("---")

    # --- Đăng ký tài khoản mới ---
    st.subheader("Đăng ký tài khoản mới")

    reg_name = st.text_input("Họ và tên", key="reg_name")
    reg_username = st.text_input(
        "Username (chỉ gồm chữ thường và số)", key="reg_username"
    )
    reg_email = st.text_input("Email", key="reg_email")
    reg_password = st.text_input(
        "Mật khẩu (tối thiểu 8 ký tự)", type="password", key="reg_password"
    )
    reg_password_confirm = st.text_input(
        "Nhập lại mật khẩu", type="password", key="reg_password_confirm"
    )

    if st.button("Đăng ký"):
        FrontendLogger.info(
            "Register attempt", {"username": reg_username, "email": reg_email}
        )

        # Kiểm tra đơn giản phía client
        if reg_password != reg_password_confirm:
            st.error("Mật khẩu nhập lại không khớp.")
        elif len(reg_password) < 8:
            st.error("Mật khẩu phải có ít nhất 8 ký tự.")
        elif not reg_name or not reg_username or not reg_email:
            st.error("Vui lòng điền đầy đủ thông tin.")
        else:
            try:
                register_url = f"{API_BASE_URL}/user"
                payload = {
                    "name": reg_name,
                    "username": reg_username,
                    "email": reg_email,
                    "password": reg_password,
                }
                FrontendLogger.api_request("POST", register_url, data=payload)

                resp = requests.post(register_url, json=payload, timeout=30)
                FrontendLogger.api_response("POST", register_url, resp.status_code)
                # Nếu lỗi (ví dụ 400/409) sẽ raise để hiển thị message
                resp.raise_for_status()

                st.success(
                    "Đăng ký thành công. Bạn có thể đăng nhập bằng tài khoản mới."
                )
            except requests.exceptions.HTTPError as exc:  # noqa: BLE001
                # Thử đọc detail từ backend
                try:
                    data = resp.json()
                    detail = data.get("detail", str(exc))
                except Exception:  # noqa: BLE001
                    detail = str(exc)
                FrontendLogger.error("Register failed with HTTP error", error=exc)
                st.error(f"Đăng ký thất bại: {detail}")
            except requests.exceptions.RequestException as exc:  # noqa: BLE001
                FrontendLogger.error("Register failed", error=exc)
                st.error(f"Đăng ký thất bại: {exc}")
            except Exception as exc:  # noqa: BLE001
                FrontendLogger.error("Register failed with unexpected error", error=exc)
                st.error(f"Đăng ký thất bại: {exc}")


if __name__ == "__main__":
    render()
