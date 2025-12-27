"""
Reusable table components.
"""

import pandas as pd
import streamlit as st

from utils.formatters import format_currency, format_date


def expenses_table(expenses: list[dict], editable: bool = True) -> None:
    """Display expenses in interactive table."""
    if not expenses:
        st.info("No expenses found")
        return

    df = pd.DataFrame(expenses)

    # Format columns
    if "amount" in df.columns:
        df["amount"] = df["amount"].apply(lambda x: format_currency(float(x)))
    if "date" in df.columns:
        df["date"] = df["date"].apply(format_date)
    if "created_at" in df.columns:
        df["created_at"] = df["created_at"].apply(format_date)

    # Select columns to display
    display_cols = []
    for col in ["date", "category_name", "amount", "description", "is_recurring"]:
        if col in df.columns:
            display_cols.append(col)

    # Display table
    st.dataframe(
        df[display_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "amount": st.column_config.TextColumn("Amount", width="medium"),
            "date": st.column_config.DateColumn("Date", width="small"),
            "description": st.column_config.TextColumn("Description", width="large"),
            "is_recurring": st.column_config.CheckboxColumn("Recurring"),
        },
    )

    if editable:
        # Action buttons for each row
        st.subheader("Actions")
        expense_options = {f"{e.get('description', 'Expense')[:50]} - {format_currency(float(e.get('amount', 0)))}": e["id"] for e in expenses}

        if expense_options:
            selected_label = st.selectbox(
                "Select expense to edit/delete",
                options=list(expense_options.keys()),
            )

            selected_id = expense_options[selected_label]

            col1, col2 = st.columns(2)
            with col1:
                if st.button("✏️ Edit", use_container_width=True, key=f"edit_{selected_id}"):
                    st.session_state["editing_expense_id"] = selected_id
                    st.rerun()

            with col2:
                if st.button("🗑️ Delete", use_container_width=True, type="primary", key=f"delete_{selected_id}"):
                    st.session_state["deleting_expense_id"] = selected_id
                    st.rerun()


def category_summary_table(data: list[dict]) -> None:
    """Display summary by category."""
    if not data:
        st.info("No category data available")
        return

    df = pd.DataFrame(data)

    # Format columns
    if "total" in df.columns:
        df["total"] = df["total"].apply(lambda x: format_currency(float(x)))
    if "percentage" in df.columns:
        df["percentage"] = df["percentage"].apply(lambda x: f"{x:.1f}%")

    # Display table
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

