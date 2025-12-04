from datetime import date

import streamlit as st

from frontend.utils.api_client import api_get, api_post


def render() -> None:
    st.title("➕ Add Expense")

    token = st.session_state.get("access_token")
    if not token:
        st.info("Vui lòng đăng nhập để thêm chi tiêu.")
        return

    # Load categories once per session
    if "categories" not in st.session_state:
        try:
            st.session_state["categories"] = api_get("/expenses/categories", token=token)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Lỗi tải danh mục: {exc}")
            return

    categories = st.session_state["categories"]
    category_options = {f"{c['name']}": c["id"] for c in categories}

    with st.form("add_expense_form"):
        amount = st.number_input("Số tiền", min_value=0.0, step=1000.0)
        category_label = st.selectbox("Danh mục", list(category_options.keys()))
        expense_date: date = st.date_input("Ngày chi tiêu", value=date.today())
        description = st.text_area("Mô tả", max_chars=200)
        is_recurring = st.checkbox("Chi phí định kỳ")

        submitted = st.form_submit_button("Lưu")

    if submitted:
        try:
            payload = {
                "amount": amount,
                "category_id": category_options[category_label],
                "date": expense_date.isoformat(),
                "description": description,
                "is_recurring": is_recurring,
            }
            api_post("/expenses", data=payload, token=token)
            st.success("Đã thêm khoản chi tiêu.")
        except Exception as exc:  # noqa: BLE001
            st.error(f"Lỗi khi thêm khoản chi tiêu: {exc}")


if __name__ == "__main__":
    render()

