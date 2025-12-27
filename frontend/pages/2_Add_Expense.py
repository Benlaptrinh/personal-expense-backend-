import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from components.forms import expense_form
from utils.api_client import ExpenseAPIClient
from utils.auth import require_auth
from utils.logger import FrontendLogger

st.set_page_config(page_title="Add Expense", page_icon="➕", layout="wide")


@require_auth
def render() -> None:
    st.title("➕ Add New Expense")
    FrontendLogger.info("Add Expense page loaded")

    api = ExpenseAPIClient()

    # Get categories
    try:
        categories = api.get_categories()

        if not categories:
            st.warning("⚠️ No categories found. Please create categories first.")
            if st.button("Go to Categories"):
                st.switch_page("pages/5_Categories.py")
            return

        # Render form
        form_data = expense_form(categories)

        if form_data:
            try:
                result = api.create_expense(form_data)
                st.success(f"✅ Expense added successfully! ID: {result.get('id')}")
                st.balloons()

                # Show added expense
                with st.expander("View added expense"):
                    st.json(result)

                # Clear form by rerunning
                st.rerun()

            except Exception as e:
                error_msg = str(e)
                if "422" in error_msg or "validation" in error_msg.lower():
                    st.error(f"❌ Validation error: {error_msg}")
                else:
                    st.error(f"❌ Failed to add expense: {error_msg}")
                FrontendLogger.error("Failed to create expense", error=e)

    except Exception as e:
        st.error(f"Error loading categories: {str(e)}")
        FrontendLogger.error("Failed to load categories", error=e)
        st.info("Please check if backend is running at http://localhost:8000")


if __name__ == "__main__":
    render()

