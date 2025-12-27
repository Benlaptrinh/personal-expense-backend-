"""
Reusable form components.
"""

from datetime import date, timedelta

import streamlit as st


def expense_form(categories: list[dict], expense_data: dict = None) -> dict | None:
    """
    Render expense form.

    Args:
        categories: List of category dicts with 'id', 'name', 'icon' (optional)
        expense_data: Existing expense data for editing (optional)

    Returns:
        dict with form data if submitted, else None
    """
    with st.form("expense_form", clear_on_submit=expense_data is None):
        st.subheader("📝 Expense Information")

        col1, col2 = st.columns(2)

        with col1:
            amount = st.number_input(
                "Amount (VND)",
                min_value=0.0,
                value=float(expense_data.get("amount", 0)) if expense_data else 0.0,
                step=1000.0,
                format="%.2f",
            )

            expense_date = st.date_input(
                "Date",
                value=(
                    date.fromisoformat(expense_data["date"]) if expense_data and "date" in expense_data else date.today()
                ),
                max_value=date.today(),
            )

        with col2:
            # Build category options
            category_options = {}
            for c in categories:
                icon = c.get("icon", "📁")
                name = c.get("name", "Unknown")
                label = f"{icon} {name}"
                category_options[label] = c["id"]

            # Find current selection index
            current_index = 0
            if expense_data and "category_id" in expense_data:
                for idx, (label, cat_id) in enumerate(category_options.items()):
                    if cat_id == expense_data["category_id"]:
                        current_index = idx
                        break

            selected_category = st.selectbox(
                "Category",
                options=list(category_options.keys()),
                index=current_index,
            )

            is_recurring = st.checkbox(
                "Recurring Expense",
                value=expense_data.get("is_recurring", False) if expense_data else False,
            )

        description = st.text_area(
            "Description",
            value=expense_data.get("description", "") if expense_data else "",
            max_chars=200,
            height=100,
        )

        submit = st.form_submit_button("💾 Save Expense", use_container_width=True)

        if submit:
            if amount <= 0:
                st.error("Amount must be greater than 0")
                return None

            if not description.strip():
                st.error("Description is required")
                return None

            return {
                "amount": amount,
                "category_id": category_options[selected_category],
                "date": expense_date.isoformat(),
                "description": description.strip(),
                "is_recurring": is_recurring,
            }

    return None


def category_form(category_data: dict = None) -> dict | None:
    """
    Render category form.

    Args:
        category_data: Existing category data for editing (optional)

    Returns:
        dict with form data if submitted, else None
    """
    with st.form("category_form", clear_on_submit=category_data is None):
        st.subheader("🏷️ Category Information")

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "Category Name",
                value=category_data.get("name", "") if category_data else "",
                max_chars=50,
            )

        with col2:
            icon = st.text_input(
                "Icon (emoji)",
                value=category_data.get("icon", "📁") if category_data else "📁",
                max_chars=5,
                help="Enter an emoji icon for this category",
            )

        description = st.text_area(
            "Description (optional)",
            value=category_data.get("description", "") if category_data else "",
            max_chars=200,
            height=100,
        )

        submit = st.form_submit_button("💾 Save Category", use_container_width=True)

        if submit:
            if not name.strip():
                st.error("Category name is required")
                return None

            result = {
                "name": name.strip(),
                "icon": icon.strip() or "📁",
            }

            if description.strip():
                result["description"] = description.strip()

            return result

    return None


def date_range_filter(default_days: int = 30, allow_all_time: bool = True) -> tuple[date | None, date | None]:
    """Date range picker with quick select options.
    
    Args:
        default_days: Default number of days to show (from today backwards)
        allow_all_time: If True, adds "All Time" option to show all expenses
    
    Returns:
        Tuple of (start_date, end_date). Both can be None if "All Time" is selected.
    """
    # Use a unique key based on the component location to avoid conflicts
    filter_key = "date_filter_all_time"
    
    # Initialize session state for "All Time" option
    if filter_key not in st.session_state:
        st.session_state[filter_key] = False

    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        if st.session_state[filter_key]:
            st.date_input("From", value=None, disabled=True, key=f"{filter_key}_disabled_start")
            start_date = None
        else:
            start_date = st.date_input("From", value=date.today() - timedelta(days=default_days), key=f"{filter_key}_start")

    with col2:
        if st.session_state[filter_key]:
            st.date_input("To", value=None, disabled=True, key=f"{filter_key}_disabled_end")
            end_date = None
        else:
            end_date = st.date_input("To", value=date.today(), key=f"{filter_key}_end")

    with col3:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if allow_all_time:
            if st.button("🌐 All Time", use_container_width=True, key=f"{filter_key}_all_time_btn"):
                st.session_state[filter_key] = True
                st.rerun()
        if st.button("📅 This Month", use_container_width=True, key=f"{filter_key}_this_month_btn"):
            st.session_state[filter_key] = False
            st.rerun()

    # If "All Time" is selected, return None values
    if st.session_state[filter_key]:
        return None, None

    return start_date, end_date

