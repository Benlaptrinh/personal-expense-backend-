import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date

import streamlit as st

from components.charts import create_bar_chart, create_line_chart, create_pie_chart
from components.forms import date_range_filter
from components.tables import category_summary_table
from utils.api_client import ExpenseAPIClient
from utils.auth import require_auth
from utils.formatters import format_currency, get_month_name_vietnamese
from utils.logger import FrontendLogger

st.set_page_config(page_title="Statistics", page_icon="📈", layout="wide")


@require_auth
def render() -> None:
    st.title("📈 Statistics Dashboard")
    FrontendLogger.info("Statistics page loaded")

    api = ExpenseAPIClient()

    # Date range filter
    st.subheader("📅 Date Range")
    start_date, end_date = date_range_filter(default_days=30)

    # Month selector
    st.subheader("📊 Monthly Report")
    col1, col2 = st.columns(2)
    with col1:
        selected_year = st.number_input("Year", min_value=2020, max_value=2100, value=date.today().year)
    with col2:
        selected_month = st.selectbox(
            "Month",
            options=list(range(1, 13)),
            format_func=lambda x: get_month_name_vietnamese(x),
            index=date.today().month - 1,
        )

    try:
        # Summary metrics
        st.divider()
        st.subheader("💰 Summary Metrics")

        total_expenses = api.get_total_expenses(start_date=start_date, end_date=end_date)
        monthly_detail = api.get_monthly_detail(selected_year, selected_month)

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Expenses", format_currency(total_expenses))

        with col2:
            monthly_total = monthly_detail.get("total", 0) if isinstance(monthly_detail, dict) else 0
            st.metric(f"{get_month_name_vietnamese(selected_month)} Total", format_currency(monthly_total))

        with col3:
            expense_count = monthly_detail.get("expense_count", 0) if isinstance(monthly_detail, dict) else 0
            st.metric("Expense Count", expense_count)

        with col4:
            avg_per_day = monthly_detail.get("average_per_day", 0) if isinstance(monthly_detail, dict) else 0
            st.metric("Avg per Day", format_currency(avg_per_day))

        # Charts
        st.divider()
        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            st.subheader("📊 Expenses by Category")
            by_category = api.get_stats_by_category(start_date=start_date, end_date=end_date)
            if by_category:
                pie_data = {item.get("category_name", "Unknown"): item.get("total", 0) for item in by_category}
                fig = create_pie_chart(pie_data, "Expenses by Category")
                st.plotly_chart(fig, use_container_width=True)

                # Show table
                category_summary_table(by_category)
            else:
                st.info("No category data available")

        with col_chart2:
            st.subheader("📈 Expense Trend")
            trend_data = api.get_trend(start_date=start_date, end_date=end_date)
            if trend_data:
                fig = create_line_chart(trend_data, "Daily Expense Trend")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No trend data available")

        # Bar chart comparison
        st.divider()
        st.subheader("📊 Category Comparison")
        by_category = api.get_stats_by_category(start_date=start_date, end_date=end_date)
        if by_category:
            bar_data = {item.get("category_name", "Unknown"): item.get("total", 0) for item in by_category}
            fig = create_bar_chart(bar_data, "Expenses by Category (Bar Chart)", orientation="v")
            st.plotly_chart(fig, use_container_width=True)

        # Monthly comparison
        st.divider()
        st.subheader("📊 Month Comparison")
        try:
            comparison = api.get_comparison(selected_year, selected_month)
            if comparison:
                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Current Month",
                        format_currency(comparison.get("current_month", {}).get("total", 0)),
                        delta=format_currency(comparison.get("difference", 0)),
                    )

                with col2:
                    st.metric(
                        "Previous Month",
                        format_currency(comparison.get("previous_month", {}).get("total", 0)),
                    )

                st.json(comparison)
        except Exception as e:
            st.info(f"Comparison data not available: {str(e)}")

        # Monthly report table
        st.divider()
        st.subheader("📋 Monthly Reports")
        try:
            monthly_reports = api.get_monthly_report()
            if monthly_reports:
                if isinstance(monthly_reports, list):
                    import pandas as pd

                    df = pd.DataFrame(monthly_reports)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                else:
                    st.json(monthly_reports)
            else:
                st.info("No monthly reports available")
        except Exception as e:
            st.info(f"Monthly reports not available: {str(e)}")

    except Exception as e:
        st.error(f"Error loading statistics: {str(e)}")
        FrontendLogger.error("Failed to load statistics", error=e)
        st.info("Please check if backend is running at http://localhost:8000")


if __name__ == "__main__":
    render()
