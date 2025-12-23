import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date, datetime, timedelta
from typing import Optional

import httpx
import streamlit as st

from utils.api_client import api_delete, api_get, api_post, api_put
from utils.logger import FrontendLogger


def format_currency(amount: float) -> str:
    """Format amount as Vietnamese Dong."""
    return f"{amount:,.0f} VND"


def format_period_type(period_type: str) -> str:
    """Format period type in Vietnamese."""
    period_map = {
        "daily": "Hàng ngày",
        "weekly": "Hàng tuần",
        "monthly": "Hàng tháng",
        "yearly": "Hàng năm",
    }
    return period_map.get(period_type, period_type)


def load_budgets(token: str) -> list[dict]:
    """Load budgets from backend API."""
    try:
        budgets = api_get("/expenses/budgets", token=token)
        FrontendLogger.info("Budgets loaded successfully", {"count": len(budgets)})
        return budgets
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load budgets", error=exc)
        st.error(f"Lỗi tải ngân sách: {exc}")
        return []


def load_categories(token: str) -> list[dict]:
    """Load categories from backend API."""
    try:
        categories = api_get("/expenses/categories", token=token)
        FrontendLogger.info("Categories loaded successfully", {"count": len(categories)})
        return categories
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load categories", error=exc)
        st.error(f"Lỗi tải danh mục: {exc}")
        return []


def load_budget_vs_actual(token: str) -> list[dict]:
    """Load budget vs actual spending from backend API."""
    try:
        data = api_get("/statistics/budget-vs-actual", token=token)
        FrontendLogger.info("Budget vs actual loaded successfully", {"count": len(data)})
        return data
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load budget vs actual", error=exc)
        st.warning(f"Không thể tải dữ liệu so sánh ngân sách: {exc}")
        return []


def calculate_progress_percentage(spent: float, budget: float) -> float:
    """Calculate progress percentage (0-100)."""
    if budget <= 0:
        return 0.0
    percentage = (spent / budget) * 100
    return min(percentage, 100.0)  # Cap at 100%


def get_progress_color(percentage: float) -> str:
    """Get color based on progress percentage."""
    if percentage >= 100:
        return "#FF4444"  # Red - over budget
    elif percentage >= 80:
        return "#FF8800"  # Orange - warning
    elif percentage >= 50:
        return "#FFAA00"  # Yellow - caution
    else:
        return "#00AA00"  # Green - good


def render() -> None:
    st.title("💰 Budgets")
    FrontendLogger.info("Budgets page loaded")

    token = st.session_state.get("access_token")
    if not token:
        FrontendLogger.warning("User not logged in - showing login prompt")
        st.info("Vui lòng đăng nhập để quản lý ngân sách.")
        return

    FrontendLogger.debug("User is logged in", {"has_token": bool(token)})

    # Load data
    if "budgets" not in st.session_state:
        st.session_state["budgets"] = load_budgets(token)
    
    if "categories" not in st.session_state:
        st.session_state["categories"] = load_categories(token)

    budgets = st.session_state["budgets"]
    categories = st.session_state["categories"]
    budget_vs_actual = load_budget_vs_actual(token)

    # Create a mapping of budget_id to actual spending
    spending_map = {item["budget_id"]: item for item in budget_vs_actual}

    # Tabs for different operations
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Tổng quan", "📋 Danh sách", "➕ Tạo mới", "✏️ Chỉnh sửa"])

    with tab1:
        st.subheader("📊 Tổng quan Ngân sách")
        
        if not budgets:
            st.info("Chưa có ngân sách nào. Hãy tạo ngân sách mới ở tab 'Tạo mới'.")
        else:
            # Summary metrics
            total_budgets = sum(b.get("amount", 0) for b in budgets)
            total_spent = sum(item.get("spent", 0) for item in budget_vs_actual)
            total_remaining = sum(item.get("remaining", 0) for item in budget_vs_actual)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Tổng ngân sách", format_currency(total_budgets))
            with col2:
                st.metric("Đã chi tiêu", format_currency(total_spent))
            with col3:
                st.metric("Còn lại", format_currency(total_remaining))
            
            st.divider()
            
            # Display budgets with progress bars
            st.subheader("Chi tiết Ngân sách")
            for budget in budgets:
                budget_id = budget["id"]
                spending_info = spending_map.get(budget_id, {
                    "spent": 0,
                    "remaining": budget["amount"],
                    "category_name": None,
                })
                
                spent = spending_info.get("spent", 0)
                budget_amount = budget.get("amount", 0)
                remaining = spending_info.get("remaining", budget_amount)
                progress = calculate_progress_percentage(spent, budget_amount)
                color = get_progress_color(progress)
                
                # Budget header
                category_id = budget.get("category_id")
                category_name = spending_info.get("category_name")
                if category_name:
                    budget_title = f"📁 {category_name}"
                else:
                    budget_title = "🌐 Tổng ngân sách"
                
                st.markdown(f"### {budget_title}")
                
                # Budget details
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.write(f"**Ngân sách:** {format_currency(budget_amount)}")
                with col2:
                    st.write(f"**Đã chi:** {format_currency(spent)}")
                with col3:
                    st.write(f"**Còn lại:** {format_currency(remaining)}")
                with col4:
                    period = format_period_type(budget.get("period_type", ""))
                    st.write(f"**Chu kỳ:** {period}")
                
                # Progress bar
                st.progress(
                    progress / 100,
                    text=f"{progress:.1f}% đã sử dụng ({format_currency(spent)} / {format_currency(budget_amount)})"
                )
                
                # Date range
                start_date = budget.get("start_date")
                end_date = budget.get("end_date")
                if start_date and end_date:
                    st.caption(f"📅 Từ {start_date} đến {end_date}")
                
                # Warning if over budget
                if progress >= 100:
                    st.warning(f"⚠️ Đã vượt quá ngân sách {format_currency(abs(remaining))}!")
                elif progress >= 80:
                    st.info(f"💡 Đã sử dụng {progress:.1f}% ngân sách. Cần kiểm soát chi tiêu.")
                
                st.divider()

    with tab2:
        st.subheader("📋 Danh sách Ngân sách")
        
        if not budgets:
            st.info("Chưa có ngân sách nào. Hãy thêm ngân sách mới ở tab 'Tạo mới'.")
        else:
            # Display budgets in a table format
            for idx, budget in enumerate(budgets):
                budget_id = budget["id"]
                spending_info = spending_map.get(budget_id, {
                    "spent": 0,
                    "remaining": budget["amount"],
                    "category_name": None,
                })
                
                spent = spending_info.get("spent", 0)
                budget_amount = budget.get("amount", 0)
                progress = calculate_progress_percentage(spent, budget_amount)
                
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([2, 1.5, 1.5, 1.5, 1])
                    
                    with col1:
                        category_id = budget.get("category_id")
                        category_name = spending_info.get("category_name")
                        if category_name:
                            st.write(f"**{category_name}**")
                        else:
                            st.write("**Tổng ngân sách**")
                        period = format_period_type(budget.get("period_type", ""))
                        st.caption(period)
                    
                    with col2:
                        st.write(f"Ngân sách:")
                        st.write(f"**{format_currency(budget_amount)}**")
                    
                    with col3:
                        st.write(f"Đã chi:")
                        st.write(f"**{format_currency(spent)}**")
                    
                    with col4:
                        remaining = spending_info.get("remaining", budget_amount)
                        st.write(f"Còn lại:")
                        st.write(f"**{format_currency(remaining)}**")
                    
                    with col5:
                        if st.button("🗑️ Xóa", key=f"delete_{budget_id}"):
                            try:
                                api_delete(f"/expenses/budgets/{budget_id}", token=token)
                                st.success(f"Đã xóa ngân sách")
                                # Reload budgets
                                del st.session_state["budgets"]
                                st.rerun()
                            except Exception as exc:  # noqa: BLE001
                                FrontendLogger.error("Failed to delete budget", error=exc)
                                st.error(f"Lỗi khi xóa ngân sách: {exc}")
                    
                    # Progress bar
                    st.progress(progress / 100)
                    
                    if idx < len(budgets) - 1:
                        st.divider()

    with tab3:
        st.subheader("➕ Tạo Ngân sách mới")
        
        with st.form("create_budget_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                amount = st.number_input(
                    "Số tiền ngân sách *",
                    min_value=0.01,
                    step=1000.0,
                    value=1000000.0,
                    help="Số tiền ngân sách (VND)"
                )
                
                period_type = st.selectbox(
                    "Chu kỳ *",
                    options=["daily", "weekly", "monthly", "yearly"],
                    format_func=format_period_type,
                    help="Chu kỳ của ngân sách"
                )
            
            with col2:
                start_date = st.date_input(
                    "Ngày bắt đầu *",
                    value=date.today(),
                    help="Ngày bắt đầu của ngân sách"
                )
                
                # Calculate end date based on period type
                if period_type == "daily":
                    default_end_date = start_date
                elif period_type == "weekly":
                    default_end_date = start_date + timedelta(days=6)
                elif period_type == "monthly":
                    # Add approximately one month
                    if start_date.month == 12:
                        default_end_date = date(start_date.year + 1, 1, start_date.day)
                    else:
                        default_end_date = date(start_date.year, start_date.month + 1, start_date.day)
                else:  # yearly
                    default_end_date = date(start_date.year + 1, start_date.month, start_date.day)
                
                end_date = st.date_input(
                    "Ngày kết thúc *",
                    value=default_end_date,
                    min_value=start_date,
                    help="Ngày kết thúc của ngân sách"
                )
            
            # Category selection (optional)
            category_options = {"Không chọn (Tổng ngân sách)": None}
            for cat in categories:
                category_options[f"{cat.get('icon', '📁')} {cat['name']}"] = cat["id"]
            
            selected_category_label = st.selectbox(
                "Danh mục (tùy chọn)",
                options=list(category_options.keys()),
                help="Chọn danh mục cho ngân sách này, hoặc để trống cho ngân sách tổng"
            )
            category_id = category_options[selected_category_label]
            
            submitted = st.form_submit_button("Tạo ngân sách", type="primary")
            
            if submitted:
                if amount <= 0:
                    st.error("Số tiền ngân sách phải lớn hơn 0.")
                    FrontendLogger.warning("Form submission rejected - invalid amount", {"amount": amount})
                elif end_date < start_date:
                    st.error("Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu.")
                    FrontendLogger.warning("Form submission rejected - invalid dates", {
                        "start_date": start_date,
                        "end_date": end_date,
                    })
                else:
                    FrontendLogger.info("Form submitted - attempting to create budget", {
                        "amount": amount,
                        "period_type": period_type,
                        "start_date": start_date.isoformat(),
                        "end_date": end_date.isoformat(),
                        "category_id": category_id,
                    })
                    try:
                        payload = {
                            "amount": float(amount),
                            "period_type": period_type,
                            "start_date": start_date.isoformat(),
                            "end_date": end_date.isoformat(),
                        }
                        if category_id is not None:
                            payload["category_id"] = category_id
                        
                        result = api_post("/expenses/budgets", data=payload, token=token)
                        FrontendLogger.info("Budget created successfully", {"budget_id": result.get("id")})
                        st.success(f"Đã tạo ngân sách thành công!")
                        # Clear budgets cache to force reload
                        if "budgets" in st.session_state:
                            del st.session_state["budgets"]
                        st.rerun()
                    except httpx.HTTPStatusError as exc:  # noqa: BLE001
                        FrontendLogger.error("Failed to create budget", error=exc)
                        try:
                            error_detail = exc.response.json()
                            if "detail" in error_detail:
                                error_message = error_detail["detail"]
                                st.error(f"Lỗi: {error_message}")
                            else:
                                st.error(f"Lỗi khi tạo ngân sách: {exc}")
                        except Exception:
                            if exc.response.status_code == 422:
                                st.error("Lỗi xác thực dữ liệu. Vui lòng kiểm tra lại thông tin nhập.")
                            else:
                                st.error(f"Lỗi khi tạo ngân sách: {exc}")
                    except Exception as exc:  # noqa: BLE001
                        FrontendLogger.error("Failed to create budget", error=exc)
                        error_msg = str(exc)
                        if "422" in error_msg or "validation" in error_msg.lower():
                            st.error("Lỗi xác thực dữ liệu. Vui lòng kiểm tra lại thông tin nhập.")
                        else:
                            st.error(f"Lỗi khi tạo ngân sách: {exc}")

    with tab4:
        st.subheader("✏️ Chỉnh sửa Ngân sách")
        
        if not budgets:
            st.info("Chưa có ngân sách nào để chỉnh sửa.")
        else:
            # Select budget to edit
            budget_options = {}
            for b in budgets:
                budget_id = b["id"]
                spending_info = spending_map.get(budget_id, {"category_name": None})
                category_name = spending_info.get("category_name")
                if category_name:
                    label = f"{category_name} - {format_currency(b['amount'])}"
                else:
                    label = f"Tổng ngân sách - {format_currency(b['amount'])}"
                budget_options[label] = b
            
            selected_label = st.selectbox("Chọn ngân sách để chỉnh sửa", list(budget_options.keys()))
            
            if selected_label:
                selected_budget = budget_options[selected_label]
                
                with st.form("update_budget_form"):
                    st.info(f"Đang chỉnh sửa ngân sách ID: {selected_budget['id']}")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        amount = st.number_input(
                            "Số tiền ngân sách *",
                            min_value=0.01,
                            step=1000.0,
                            value=float(selected_budget.get("amount", 0)),
                            help="Số tiền ngân sách (VND)"
                        )
                        
                        period_type = st.selectbox(
                            "Chu kỳ *",
                            options=["daily", "weekly", "monthly", "yearly"],
                            index=["daily", "weekly", "monthly", "yearly"].index(
                                selected_budget.get("period_type", "monthly")
                            ),
                            format_func=format_period_type,
                            help="Chu kỳ của ngân sách"
                        )
                    
                    with col2:
                        current_start = selected_budget.get("start_date")
                        if isinstance(current_start, str):
                            current_start = datetime.fromisoformat(current_start).date()
                        elif current_start is None:
                            current_start = date.today()
                        
                        start_date = st.date_input(
                            "Ngày bắt đầu *",
                            value=current_start,
                            help="Ngày bắt đầu của ngân sách"
                        )
                        
                        current_end = selected_budget.get("end_date")
                        if isinstance(current_end, str):
                            current_end = datetime.fromisoformat(current_end).date()
                        elif current_end is None:
                            current_end = start_date + timedelta(days=30)
                        
                        end_date = st.date_input(
                            "Ngày kết thúc *",
                            value=current_end,
                            min_value=start_date,
                            help="Ngày kết thúc của ngân sách"
                        )
                    
                    # Category selection
                    current_category_id = selected_budget.get("category_id")
                    category_options = {"Không chọn (Tổng ngân sách)": None}
                    for cat in categories:
                        category_options[f"{cat.get('icon', '📁')} {cat['name']}"] = cat["id"]
                    
                    # Find current category label
                    current_label = "Không chọn (Tổng ngân sách)"
                    for label, cat_id in category_options.items():
                        if cat_id == current_category_id:
                            current_label = label
                            break
                    
                    selected_category_label = st.selectbox(
                        "Danh mục (tùy chọn)",
                        options=list(category_options.keys()),
                        index=list(category_options.keys()).index(current_label),
                        help="Chọn danh mục cho ngân sách này, hoặc để trống cho ngân sách tổng"
                    )
                    category_id = category_options[selected_category_label]
                    
                    submitted = st.form_submit_button("Cập nhật", type="primary")
                    
                    if submitted:
                        if amount <= 0:
                            st.error("Số tiền ngân sách phải lớn hơn 0.")
                            FrontendLogger.warning("Form submission rejected - invalid amount", {"amount": amount})
                        elif end_date < start_date:
                            st.error("Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu.")
                            FrontendLogger.warning("Form submission rejected - invalid dates", {
                                "start_date": start_date,
                                "end_date": end_date,
                            })
                        else:
                            FrontendLogger.info("Form submitted - attempting to update budget", {
                                "budget_id": selected_budget["id"],
                                "amount": amount,
                                "period_type": period_type,
                                "start_date": start_date.isoformat(),
                                "end_date": end_date.isoformat(),
                                "category_id": category_id,
                            })
                            try:
                                payload = {}
                                
                                # Only include fields that changed
                                if float(amount) != float(selected_budget.get("amount", 0)):
                                    payload["amount"] = float(amount)
                                
                                if period_type != selected_budget.get("period_type"):
                                    payload["period_type"] = period_type
                                
                                if start_date.isoformat() != str(selected_budget.get("start_date", "")):
                                    payload["start_date"] = start_date.isoformat()
                                
                                if end_date.isoformat() != str(selected_budget.get("end_date", "")):
                                    payload["end_date"] = end_date.isoformat()
                                
                                if category_id != selected_budget.get("category_id"):
                                    payload["category_id"] = category_id
                                
                                if payload:
                                    result = api_put(
                                        f"/expenses/budgets/{selected_budget['id']}",
                                        data=payload,
                                        token=token
                                    )
                                    FrontendLogger.info("Budget updated successfully", {"budget_id": result.get("id")})
                                    st.success(f"Đã cập nhật ngân sách thành công!")
                                    # Clear budgets cache to force reload
                                    if "budgets" in st.session_state:
                                        del st.session_state["budgets"]
                                    st.rerun()
                                else:
                                    st.info("Không có thay đổi nào để cập nhật.")
                            except httpx.HTTPStatusError as exc:  # noqa: BLE001
                                FrontendLogger.error("Failed to update budget", error=exc)
                                try:
                                    error_detail = exc.response.json()
                                    if "detail" in error_detail:
                                        error_message = error_detail["detail"]
                                        if exc.response.status_code == 404:
                                            st.error("Ngân sách không tồn tại.")
                                        else:
                                            st.error(f"Lỗi: {error_message}")
                                    else:
                                        st.error(f"Lỗi khi cập nhật ngân sách: {exc}")
                                except Exception:
                                    if exc.response.status_code == 404:
                                        st.error("Ngân sách không tồn tại.")
                                    elif exc.response.status_code == 422:
                                        st.error("Lỗi xác thực dữ liệu. Vui lòng kiểm tra lại thông tin nhập.")
                                    else:
                                        st.error(f"Lỗi khi cập nhật ngân sách: {exc}")
                            except Exception as exc:  # noqa: BLE001
                                FrontendLogger.error("Failed to update budget", error=exc)
                                error_msg = str(exc)
                                if "404" in error_msg:
                                    st.error("Ngân sách không tồn tại.")
                                elif "422" in error_msg or "validation" in error_msg.lower():
                                    st.error("Lỗi xác thực dữ liệu. Vui lòng kiểm tra lại thông tin nhập.")
                                else:
                                    st.error(f"Lỗi khi cập nhật ngân sách: {exc}")


if __name__ == "__main__":
    render()
