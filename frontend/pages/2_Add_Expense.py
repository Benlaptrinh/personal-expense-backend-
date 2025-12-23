import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date

import httpx
import streamlit as st

from utils.api_client import api_get, api_post
from utils.logger import FrontendLogger


def render() -> None:
    st.title("➕ Add Expense")
    FrontendLogger.info("Add Expense page loaded")

    token = st.session_state.get("access_token")
    if not token:
        FrontendLogger.warning("User not logged in - showing login prompt")
        st.info("Vui lòng đăng nhập để thêm chi tiêu.")
        return

    FrontendLogger.debug("User is logged in", {"has_token": bool(token)})

    # Load categories once per session
    if "categories" not in st.session_state:
        FrontendLogger.info("Loading categories from backend")
        try:
            st.session_state["categories"] = api_get("/expenses/categories", token=token)
            FrontendLogger.info("Categories loaded successfully", {"count": len(st.session_state["categories"])})
        except Exception as exc:  # noqa: BLE001
            FrontendLogger.error("Failed to load categories", error=exc)
            st.error(f"Lỗi tải danh mục: {exc}")
            return

    categories = st.session_state["categories"]
    category_options = {f"{c['name']}": c["id"] for c in categories}

    with st.form("add_expense_form"):
        amount = st.number_input("Số tiền", min_value=0.01, step=1000.0, value=0.01)
        category_label = st.selectbox("Danh mục", list(category_options.keys()))
        expense_date: date = st.date_input("Ngày chi tiêu", value=date.today())
        description = st.text_area("Mô tả", max_chars=200)
        is_recurring = st.checkbox("Chi phí định kỳ")

        submitted = st.form_submit_button("Lưu")

    if submitted:
        # Validate amount before submission
        if amount <= 0:
            st.error("Số tiền phải lớn hơn 0.")
            FrontendLogger.warning("Form submission rejected - amount is 0 or negative", {"amount": amount})
            return

        FrontendLogger.info("Form submitted - attempting to create expense", {
            "amount": amount,
            "category": category_label,
            "date": expense_date.isoformat(),
        })
        try:
            payload = {
                "amount": amount,
                "category_id": category_options[category_label],
                "date": expense_date.isoformat(),
                "description": description,
                "is_recurring": is_recurring,
            }
            result = api_post("/expenses", data=payload, token=token)
            FrontendLogger.info("Expense created successfully", {"expense_id": result.get("id")})
            st.success("Đã thêm khoản chi tiêu.")
            # Clear categories cache to force reload
            if "categories" in st.session_state:
                del st.session_state["categories"]
        except httpx.HTTPStatusError as exc:  # noqa: BLE001
            # Handle 422 validation errors specifically
            if exc.response.status_code == 422:
                try:
                    error_detail = exc.response.json()
                    if "detail" in error_detail:
                        error_messages = []
                        for error in error_detail["detail"]:
                            field = error.get("loc", ["unknown"])[-1]
                            msg = error.get("msg", "Validation error")
                            error_messages.append(f"{field}: {msg}")
                        error_msg = "Lỗi xác thực dữ liệu:\n" + "\n".join(f"- {msg}" for msg in error_messages)
                        st.error(error_msg)
                    else:
                        st.error(f"Lỗi xác thực dữ liệu: {error_detail}")
                except Exception:
                    st.error(f"Lỗi khi thêm khoản chi tiêu: {exc}")
            else:
                st.error(f"Lỗi khi thêm khoản chi tiêu: {exc}")
            FrontendLogger.error("Failed to create expense", error=exc)
        except Exception as exc:  # noqa: BLE001
            FrontendLogger.error("Failed to create expense", error=exc)
            st.error(f"Lỗi khi thêm khoản chi tiêu: {exc}")


if __name__ == "__main__":
    render()

