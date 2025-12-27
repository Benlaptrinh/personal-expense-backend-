import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from components.forms import date_range_filter, expense_form
from components.tables import expenses_table
from utils.api_client import ExpenseAPIClient
from utils.auth import require_auth
from utils.logger import FrontendLogger

st.set_page_config(page_title="View Expenses", page_icon="📝", layout="wide")


@require_auth
def render() -> None:
    st.title("📝 View & Manage Expenses")
    FrontendLogger.info("View Expenses page loaded")

    api = ExpenseAPIClient()

    # Show current user info for debugging
    user_info = st.session_state.get("user", {})
    if user_info:
        with st.expander("👤 Current User Info", expanded=False):
            st.json({"id": user_info.get("id"), "username": user_info.get("username"), "email": user_info.get("email")})

    # Filters
    st.subheader("🔍 Filters")
    col1, col2 = st.columns([3, 1])

    with col1:
        # Default to 6 months (180 days) to match sample data generation
        start_date, end_date = date_range_filter(default_days=180, allow_all_time=True)

    with col2:
        try:
            categories = api.get_categories()
            category_options = {"All": None} | {c.get("name", "Unknown"): c["id"] for c in categories}
            selected_category = st.selectbox("Category", options=list(category_options.keys()))
        except Exception:
            category_options = {"All": None}
            selected_category = "All"

    # Fetch expenses
    try:
        # Debug info
        debug_info = {
            "start_date": start_date.isoformat() if start_date else "None (All Time)",
            "end_date": end_date.isoformat() if end_date else "None (All Time)",
            "category": selected_category,
        }
        
        expenses = api.get_expenses(
            category_id=category_options.get(selected_category),
            start_date=start_date,
            end_date=end_date,
        )

        # Show debug info in expander
        with st.expander("🔍 Debug Info", expanded=False):
            st.json(debug_info)
            if expenses:
                dates = [e.get("date") for e in expenses if e.get("date")]
                if dates:
                    st.write(f"Date range in results: {min(dates)} to {max(dates)}")
                st.write(f"Sample expense IDs: {[e.get('id') for e in expenses[:5]]}")

        st.write(f"**Found {len(expenses)} expenses**")

        if expenses:
            # Display table
            expenses_table(expenses, editable=True)

            # Handle edit
            if "editing_expense_id" in st.session_state:
                expense_id = st.session_state["editing_expense_id"]
                expense = next((e for e in expenses if e["id"] == expense_id), None)

                if expense:
                    st.divider()
                    st.subheader("✏️ Edit Expense")

                    try:
                        categories = api.get_categories()
                        updated_data = expense_form(categories, expense_data=expense)

                        if updated_data:
                            try:
                                api.update_expense(expense_id, updated_data)
                                st.success("✅ Expense updated successfully!")
                                del st.session_state["editing_expense_id"]
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Update failed: {str(e)}")
                                FrontendLogger.error("Failed to update expense", error=e)

                        if st.button("❌ Cancel Edit"):
                            del st.session_state["editing_expense_id"]
                            st.rerun()
                    except Exception as e:
                        st.error(f"Error loading categories: {str(e)}")

            # Handle delete
            if "deleting_expense_id" in st.session_state:
                expense_id = st.session_state["deleting_expense_id"]
                expense = next((e for e in expenses if e["id"] == expense_id), None)

                if expense:
                    st.divider()
                    st.warning(f"⚠️ Are you sure you want to delete this expense?")
                    st.write(f"**Description:** {expense.get('description', 'N/A')}")
                    st.write(f"**Amount:** {expense.get('amount', 0):,.0f} VND")
                    st.write(f"**Date:** {expense.get('date', 'N/A')}")

                    col1, col2 = st.columns(2)

                    with col1:
                        if st.button("✅ Yes, Delete", type="primary", use_container_width=True):
                            try:
                                api.delete_expense(expense_id)
                                st.success("✅ Expense deleted successfully!")
                                del st.session_state["deleting_expense_id"]
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Delete failed: {str(e)}")
                                FrontendLogger.error("Failed to delete expense", error=e)

                    with col2:
                        if st.button("❌ Cancel", use_container_width=True):
                            del st.session_state["deleting_expense_id"]
                            st.rerun()

        else:
            st.info("No expenses found with selected filters")

    except Exception as e:
        st.error(f"Error: {str(e)}")
        FrontendLogger.error("Failed to load expenses", error=e)
        st.info("Please check if backend is running at http://localhost:8000")


if __name__ == "__main__":
    render()
