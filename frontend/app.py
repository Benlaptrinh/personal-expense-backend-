import sys
from pathlib import Path

# Add frontend folder to path
sys.path.insert(0, str(Path(__file__).parent))

from datetime import date, timedelta

import streamlit as st

from components.charts import create_line_chart, create_pie_chart
from components.tables import expenses_table
from utils.api_client import ExpenseAPIClient
from utils.auth import check_authentication, login_page, logout
from utils.formatters import format_currency
from utils.logger import FrontendLogger, render_debug_panel

st.set_page_config(page_title="Personal Expense Manager", page_icon="💰", layout="wide")


def main() -> None:
    # Sidebar
    st.sidebar.title("💰 Personal Expense Manager")

    # Check authentication
    if not check_authentication():
        login_page()
        st.stop()

    # Logout button
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        logout()

    # Navigation
    st.sidebar.markdown("### Navigation")
    st.sidebar.markdown(
        """
        - 🏠 Home
        - ➕ Add Expense
        - 📝 View Expenses
        - 📈 Statistics
        - 🏷️ Categories
        - 📁 Import / Export
        """
    )

    # Add debug panel
    render_debug_panel()

    # Main content
    st.title("💰 Personal Expense Manager")
    st.markdown("### Welcome back! Here's your expense overview")

    # Initialize API client
    api = ExpenseAPIClient()

    # Quick Stats Row
    col1, col2, col3, col4 = st.columns(4)

    try:
        # Get this month data
        today = date.today()
        start_of_month = today.replace(day=1)

        month_expenses = api.get_expenses(start_date=start_of_month, end_date=today)
        total_this_month = sum(float(e.get("amount", 0)) for e in month_expenses)

        # Get all time total
        all_expenses = api.get_expenses()
        total_all_time = sum(float(e.get("amount", 0)) for e in all_expenses)

        # Get categories count
        categories = api.get_categories()

        with col1:
            st.metric("💵 Total (All Time)", format_currency(total_all_time))

        with col2:
            st.metric("📅 This Month", format_currency(total_this_month))

        with col3:
            st.metric("🏷️ Categories", len(categories))

        with col4:
            st.metric("📝 Expenses", len(month_expenses))

        st.divider()

        # Charts Row
        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            st.subheader("📊 This Month by Category")
            # Get monthly stats
            month_stats = api.get_stats_by_category(start_date=start_of_month, end_date=today)
            if month_stats:
                pie_data = {item.get("category_name", "Unknown"): item.get("total", 0) for item in month_stats}
                fig = create_pie_chart(pie_data, "This Month Expenses by Category")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No expenses this month")

        with col_chart2:
            st.subheader("📈 Last 7 Days Trend")
            week_ago = today - timedelta(days=7)
            trend_data = api.get_trend(start_date=week_ago, end_date=today)
            if trend_data:
                fig = create_line_chart(trend_data, "Last 7 Days Expense Trend")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No expenses in last 7 days")

        st.divider()

        # Recent Expenses
        st.subheader("📝 Recent Expenses (Last 10)")
        recent = sorted(all_expenses, key=lambda x: x.get("created_at", ""), reverse=True)[:10]
        if recent:
            expenses_table(recent, editable=False)
        else:
            st.info("No expenses yet. Add your first expense!")

    except Exception as e:
        st.error(f"Error loading dashboard: {str(e)}")
        st.info("Please check if backend is running at http://localhost:8000")
        FrontendLogger.error("Dashboard load error", error=e)


if __name__ == "__main__":
    main()


