import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date, timedelta

import streamlit as st

from components.charts import create_pie_chart
from utils.api_client import ExpenseAPIClient, api_get
from utils.auth import require_auth
from utils.formatters import format_currency, get_month_name_vietnamese
from utils.logger import FrontendLogger

st.set_page_config(page_title="Home", page_icon="🏠", layout="wide")


def calculate_budget_status(spent: float, budget: float) -> tuple[str, str, float]:
    """Calculate budget status and return (status_text, color, percentage)."""
    if budget <= 0:
        return "Chưa có ngân sách", "#888888", 0.0
    
    percentage = (spent / budget) * 100
    
    if percentage >= 100:
        return "⚠️ Vượt quá ngân sách", "#FF4444", min(percentage, 150.0)
    elif percentage >= 80:
        return "🔶 Gần hết ngân sách", "#FF8800", percentage
    elif percentage >= 50:
        return "🟡 Đã dùng một nửa", "#FFAA00", percentage
    else:
        return "✅ Trong ngân sách", "#00AA00", percentage


@require_auth
def render() -> None:
    st.title("🏠 Tổng quan")
    FrontendLogger.info("Home page loaded")

    api = ExpenseAPIClient()
    token = st.session_state.get("access_token")

    try:
        today = date.today()
        start_of_month = today.replace(day=1)
        start_of_week = today - timedelta(days=today.weekday())
        
        # ========== 1. QUICK STATS METRICS ==========
        st.subheader("📊 Thống kê nhanh")
        
        # Get data
        month_expenses = api.get_expenses(start_date=start_of_month, end_date=today)
        week_expenses = api.get_expenses(start_date=start_of_week, end_date=today)
        all_expenses = api.get_expenses()
        categories = api.get_categories()
        
        total_this_month = sum(float(e.get("amount", 0)) for e in month_expenses)
        total_this_week = sum(float(e.get("amount", 0)) for e in week_expenses)
        total_all_time = sum(float(e.get("amount", 0)) for e in all_expenses)
        
        # Calculate average per day this month
        days_in_month = today.day
        avg_per_day = total_this_month / days_in_month if days_in_month > 0 else 0
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "💰 Tháng này",
                format_currency(total_this_month),
                delta=f"{len(month_expenses)} giao dịch"
            )
        
        with col2:
            st.metric(
                "📅 Tuần này",
                format_currency(total_this_week),
                delta=f"{len(week_expenses)} giao dịch"
            )
        
        with col3:
            st.metric(
                "📈 Trung bình/ngày",
                format_currency(avg_per_day)
            )
        
        with col4:
            st.metric(
                "🏷️ Danh mục",
                len(categories)
            )
        
        st.divider()
        
        # ========== 2. BUDGET WARNINGS ==========
        st.subheader("⚠️ Cảnh báo Ngân sách")
        
        try:
            if token:
                budget_vs_actual = api_get("/statistics/budget-vs-actual", token=token, params=None)
                budgets = api_get("/expenses/budgets", token=token, params=None)
                
                if budgets and budget_vs_actual:
                    spending_map = {item["budget_id"]: item for item in budget_vs_actual}
                    warning_budgets = []
                    
                    for budget in budgets:
                        budget_id = budget["id"]
                        spending_info = spending_map.get(budget_id, {"spent": 0, "remaining": budget["amount"]})
                        spent = spending_info.get("spent", 0)
                        budget_amount = budget.get("amount", 0)
                        percentage = (spent / budget_amount * 100) if budget_amount > 0 else 0
                        
                        if percentage >= 80:  # Show warnings for budgets >= 80%
                            category_name = spending_info.get("category_name", "Tổng ngân sách")
                            warning_budgets.append({
                                "name": category_name,
                                "spent": spent,
                                "budget": budget_amount,
                                "remaining": spending_info.get("remaining", budget_amount - spent),
                                "percentage": percentage
                            })
                    
                    if warning_budgets:
                        for warning in warning_budgets:
                            status_text, color, _ = calculate_budget_status(warning["spent"], warning["budget"])
                            
                            with st.container():
                                col1, col2 = st.columns([3, 1])
                                with col1:
                                    st.markdown(f"**{warning['name']}**")
                                    st.progress(
                                        min(warning["percentage"] / 100, 1.0),
                                        text=f"{warning['percentage']:.1f}% - {format_currency(warning['spent'])} / {format_currency(warning['budget'])}"
                                    )
                                with col2:
                                    remaining = warning["remaining"]
                                    if remaining < 0:
                                        st.error(f"Vượt: {format_currency(abs(remaining))}")
                                    else:
                                        st.info(f"Còn: {format_currency(remaining)}")
                        st.caption("💡 Xem chi tiết tại trang **Budgets**")
                    else:
                        st.success("✅ Tất cả ngân sách đều trong tầm kiểm soát!")
                else:
                    st.info("💡 Chưa có ngân sách nào. Hãy tạo ngân sách tại trang **Budgets**")
        except Exception as e:
            FrontendLogger.warning("Could not load budget warnings", error=e)
            st.caption("Không thể tải thông tin ngân sách")
        
        st.divider()
        
        # ========== 3. QUICK INSIGHTS ==========
        st.subheader("💡 Thông tin nhanh")
        
        col_insight1, col_insight2, col_insight3 = st.columns(3)
        
        with col_insight1:
            # Top spending category this month
            if month_expenses:
                category_totals = {}
                for expense in month_expenses:
                    cat_name = expense.get("category_name", "Không phân loại")
                    amount = float(expense.get("amount", 0))
                    category_totals[cat_name] = category_totals.get(cat_name, 0) + amount
                
                if category_totals:
                    top_category = max(category_totals.items(), key=lambda x: x[1])
                    st.metric(
                        "🏆 Danh mục chi nhiều nhất",
                        top_category[0],
                        delta=format_currency(top_category[1])
                    )
        
        with col_insight2:
            # Days until month end
            if today.month == 12:
                month_end = date(today.year + 1, 1, 1) - timedelta(days=1)
            else:
                month_end = date(today.year, today.month + 1, 1) - timedelta(days=1)
            days_left = (month_end - today).days
            st.metric(
                "📅 Còn lại trong tháng",
                f"{days_left} ngày"
            )
        
        with col_insight3:
            # Projected monthly total
            if days_in_month > 0 and total_this_month > 0:
                projected_total = (total_this_month / days_in_month) * month_end.day
                st.metric(
                    "📊 Dự kiến tháng này",
                    format_currency(projected_total),
                    delta=f"{((projected_total - total_this_month) / total_this_month * 100):+.1f}%" if total_this_month > 0 else None
                )
        
        st.divider()
        
        # ========== 4. QUICK CHART - This Month by Category ==========
        st.subheader("📊 Chi tiêu tháng này theo danh mục")
        
        if month_expenses:
            category_totals = {}
            for expense in month_expenses:
                cat_name = expense.get("category_name", "Không phân loại")
                amount = float(expense.get("amount", 0))
                category_totals[cat_name] = category_totals.get(cat_name, 0) + amount
            
            if category_totals:
                fig = create_pie_chart(category_totals, "Chi tiêu tháng này")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Chưa có dữ liệu chi tiêu trong tháng này")
        else:
            st.info("Chưa có chi tiêu nào trong tháng này. Hãy thêm chi tiêu đầu tiên!")
        
        st.divider()
        
        # ========== 5. RECENT EXPENSES (Last 5) ==========
        st.subheader("📝 Chi tiêu gần đây")
        
        if all_expenses:
            recent = sorted(all_expenses, key=lambda x: x.get("created_at", ""), reverse=True)[:5]
            
            for expense in recent:
                with st.container():
                    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                    
                    with col1:
                        desc = expense.get("description", "Không có mô tả")
                        st.write(f"**{desc}**")
                    
                    with col2:
                        cat_name = expense.get("category_name", "Không phân loại")
                        st.caption(f"🏷️ {cat_name}")
                    
                    with col3:
                        amount = float(expense.get("amount", 0))
                        st.write(f"💰 {format_currency(amount)}")
                    
                    with col4:
                        exp_date = expense.get("date", "")
                        if exp_date:
                            st.caption(exp_date)
                    
                    st.divider()
            
            st.caption("💡 Xem tất cả chi tiêu tại trang **View Expenses**")
        else:
            st.info("Chưa có chi tiêu nào. Hãy thêm chi tiêu đầu tiên tại trang **Add Expense**!")
        
        st.divider()
        
        # ========== 6. QUICK ACTIONS ==========
        st.subheader("⚡ Thao tác nhanh")
        
        col_action1, col_action2, col_action3, col_action4 = st.columns(4)
        
        with col_action1:
            if st.button("➕ Thêm Chi tiêu", use_container_width=True, type="primary"):
                st.switch_page("pages/2_Add_Expense.py")
        
        with col_action2:
            if st.button("📝 Xem Tất cả", use_container_width=True):
                st.switch_page("pages/3_View_Expenses.py")
        
        with col_action3:
            if st.button("📈 Thống kê", use_container_width=True):
                st.switch_page("pages/4_Statistics.py")
        
        with col_action4:
            if st.button("💰 Ngân sách", use_container_width=True):
                st.switch_page("pages/6_Budgets.py")
        
    except Exception as e:
        st.error(f"Lỗi khi tải dữ liệu: {str(e)}")
        FrontendLogger.error("Failed to load home page data", error=e)
        st.info("Vui lòng kiểm tra kết nối với backend tại http://localhost:8000")


if __name__ == "__main__":
    render()


