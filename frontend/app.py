import streamlit as st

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

    st.title("Personal Expense Manager - Dashboard")
    st.write("This is the main entry point for the Streamlit frontend.")


if __name__ == "__main__":
    main()


