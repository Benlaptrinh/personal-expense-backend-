import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date

import streamlit as st

from components.charts import (
    create_bar_chart,
    create_line_chart,
    create_pie_chart,
)
from components.forms import date_range_filter
from components.tables import category_summary_table
from utils.api_client import ExpenseAPIClient
from utils.auth import require_auth
from utils.formatters import format_currency, get_month_name_vietnamese
from utils.logger import FrontendLogger

st.set_page_config(page_title="Statistics", page_icon="📈", layout="wide")


def render_filter_indicator(filter_type: str, is_active: bool) -> None:
    """Render visual indicator showing which filter affects a section."""
    if is_active:
        if filter_type == "date_range":
            st.caption(
                "🔵 Filtered by Date Range",
                help="This section is affected by the Date Range filter above",
            )
        elif filter_type == "monthly_report":
            st.caption(
                "🟢 Filtered by Monthly Report",
                help="This section is affected by the Monthly Report filter above",
            )
        elif filter_type == "both":
            st.caption(
                "🔵🟢 Filtered by Date Range & Monthly Report",
                help="This section is affected by both filters above",
            )
    else:
        st.caption(
            "⚪ Not filtered",
            help="This section shows all data without filters",
        )


def reset_filters() -> None:
    """Reset all filters to default values."""
    # Reset date range filter state
    if "date_filter_all_time" in st.session_state:
        st.session_state["date_filter_all_time"] = False
    # Reset monthly report to current month
    # Note: We can't directly reset number_input/selectbox, but we can trigger rerun
    st.rerun()


@require_auth
def render() -> None:
    st.title("📈 Statistics Dashboard")
    FrontendLogger.info("Statistics page loaded")

    api = ExpenseAPIClient()

    # Filter section with reset button
    filter_col1, filter_col2 = st.columns([4, 1])

    with filter_col1:
        # Date range filter
        st.subheader("📅 Date Range")
        with st.expander("ℹ️ How Date Range Filter Works", expanded=False):
            st.markdown("""
            The **Date Range** filter affects:
            - 💰 **Total Expenses** metric
            - 📊 **Expenses by Category** (pie chart & table)
            - 📈 **Expense Trend** (line chart)
            - 📊 **Category Comparison** (bar chart)

            Use this filter to analyze expenses within a specific time period.
            """)
        start_date, end_date = date_range_filter(default_days=30)

        # Month selector
        st.subheader("📊 Monthly Report")
        with st.expander("ℹ️ How Monthly Report Filter Works", expanded=False):
            st.markdown("""
            The **Monthly Report** filter affects:
            - 💰 **Monthly Total**, **Expense Count**, and **Avg per Day** metrics
            - 📊 **Month Comparison** (current vs previous month)

            Use this filter to focus on a specific month's detailed statistics.
            """)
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

    with filter_col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button("🔄 Reset Filters", use_container_width=True, help="Reset all filters to default values"):
            reset_filters()

    try:
        # Summary metrics
        st.divider()
        col_title1, col_indicator1 = st.columns([10, 1])
        with col_title1:
            st.subheader("💰 Summary Metrics")
        with col_indicator1:
            st.write("")  # Spacing
            st.caption(
                "🔵🟢",
                help=(
                    "This section shows mixed data: Total Expenses uses Date Range "
                    "filter, while Monthly metrics use Monthly Report filter"
                ),
            )

        total_expenses = api.get_total_expenses(start_date=start_date, end_date=end_date)
        monthly_detail = api.get_monthly_detail(selected_year, selected_month)

        # Show active filter indicators
        date_range_active = start_date is not None or end_date is not None
        if date_range_active:
            render_filter_indicator("date_range", True)

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Expenses", format_currency(total_expenses))
            st.caption("🔵 Date Range", help="Filtered by Date Range filter")

        with col2:
            monthly_total = (
                monthly_detail.get("total", 0)
                if isinstance(monthly_detail, dict)
                else 0
            )
            st.metric(
                f"{get_month_name_vietnamese(selected_month)} Total",
                format_currency(monthly_total),
            )
            st.caption("🟢 Monthly Report", help="Filtered by Monthly Report filter")

        with col3:
            expense_count = (
                monthly_detail.get("expense_count", 0)
                if isinstance(monthly_detail, dict)
                else 0
            )
            st.metric("Expense Count", expense_count)
            st.caption("🟢 Monthly Report", help="Filtered by Monthly Report filter")

        with col4:
            avg_per_day = (
                monthly_detail.get("average_per_day", 0)
                if isinstance(monthly_detail, dict)
                else 0
            )
            st.metric("Avg per Day", format_currency(avg_per_day))
            st.caption("🟢 Monthly Report", help="Filtered by Monthly Report filter")

        # Charts
        st.divider()
        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            col_title2, col_indicator2 = st.columns([10, 1])
            with col_title2:
                st.subheader("📊 Expenses by Category")
            with col_indicator2:
                st.write("")  # Spacing
                render_filter_indicator("date_range", date_range_active)
            by_category = api.get_stats_by_category(
                start_date=start_date, end_date=end_date
            )
            if by_category:
                pie_data = {
                    item.get("category_name", "Unknown"): item.get("total", 0)
                    for item in by_category
                }
                fig = create_pie_chart(pie_data, "Expenses by Category")
                st.plotly_chart(fig, use_container_width=True)

                # Show table
                category_summary_table(by_category)
            else:
                st.info("No category data available")

        with col_chart2:
            col_title3, col_indicator3 = st.columns([10, 1])
            with col_title3:
                st.subheader("📈 Expense Trend")
            with col_indicator3:
                st.write("")  # Spacing
                render_filter_indicator("date_range", date_range_active)
            trend_data = api.get_trend(start_date=start_date, end_date=end_date)
            if trend_data:
                fig = create_line_chart(trend_data, "Daily Expense Trend")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No trend data available")

        # Bar chart comparison
        st.divider()
        col_title4, col_indicator4 = st.columns([10, 1])
        with col_title4:
            st.subheader("📊 Category Comparison")
        with col_indicator4:
            st.write("")  # Spacing
            render_filter_indicator("date_range", date_range_active)
        # Reuse by_category from above to avoid duplicate API call
        if by_category:
            bar_data = {
                item.get("category_name", "Unknown"): item.get("total", 0)
                for item in by_category
            }
            fig = create_bar_chart(bar_data, "Expenses by Category (Bar Chart)", orientation="v")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category data available")

        # Monthly comparison
        st.divider()
        col_title5, col_indicator5 = st.columns([10, 1])
        with col_title5:
            st.subheader("📊 Month Comparison")
        with col_indicator5:
            st.write("")  # Spacing
            render_filter_indicator("monthly_report", True)
        try:
            comparison = api.get_comparison(selected_year, selected_month)
            if comparison:
                # Backend returns: current_total, previous_total, change_amount, change_percentage
                current_total = comparison.get("current_total", 0)
                previous_total = comparison.get("previous_total", 0)
                change_amount = comparison.get("change_amount", 0)
                change_percentage = comparison.get("change_percentage", 0)

                col1, col2 = st.columns(2)

                with col1:
                    # Format delta with percentage if available
                    delta_value = format_currency(change_amount)
                    if change_percentage != 0:
                        delta_value = f"{delta_value} ({change_percentage:+.2f}%)"
                    st.metric(
                        "Current Month",
                        format_currency(current_total),
                        delta=delta_value if change_amount != 0 else None,
                    )

                with col2:
                    st.metric(
                        "Previous Month",
                        format_currency(previous_total),
                    )

                # Show detailed comparison in expander
                with st.expander("📊 Detailed Comparison Data", expanded=False):
                    st.json(comparison)
        except Exception as e:
            st.info(f"Comparison data not available: {str(e)}")

        # Monthly report table
        st.divider()
        col_title6, col_indicator6 = st.columns([10, 1])
        with col_title6:
            st.subheader("📋 Monthly Reports")
        with col_indicator6:
            st.write("")  # Spacing
            render_filter_indicator("none", False)
        st.caption(
            "💡 This table shows all monthly summaries across all time periods. "
            "It is not affected by the Date Range or Monthly Report filters above."
        )

        # Option to filter by specific month
        show_all_months = st.checkbox("Show all months", value=True, key="show_all_months")

        try:
            if show_all_months:
                # Show all monthly reports
                monthly_reports = api.get_monthly_report()
            else:
                # Show detailed report for selected month
                monthly_reports = api.get_monthly_report(
                    year=selected_year, month=selected_month
                )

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
