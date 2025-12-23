import sys
from pathlib import Path

# Add frontend folder to path
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st

from utils.logger import FrontendLogger, render_debug_panel

st.set_page_config(page_title="Personal Expense Manager", layout="wide")


def main() -> None:
    st.sidebar.title("Personal Expense Manager")
    st.sidebar.markdown(
        """
        - Home
        - Add Expense
        - View Expenses
        - Statistics
        - Categories
        - Budgets
        - Import / Export
        - Settings / Account
        """
    )

    # Add debug panel
    render_debug_panel()

    st.title("Personal Expense Manager - Dashboard")
    st.write("This is the main entry point for the Streamlit frontend.")

    # Log page load
    FrontendLogger.info("Home page loaded")


if __name__ == "__main__":
    main()


