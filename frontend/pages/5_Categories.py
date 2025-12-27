import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from components.forms import category_form
from utils.api_client import ExpenseAPIClient
from utils.auth import require_auth
from utils.logger import FrontendLogger

st.set_page_config(page_title="Categories", page_icon="🏷️", layout="wide")


@require_auth
def render() -> None:
    st.title("🏷️ Category Management")
    FrontendLogger.info("Categories page loaded")

    api = ExpenseAPIClient()

    # Tabs for different operations
    tab1, tab2 = st.tabs(["📋 List Categories", "➕ Add Category"])

    with tab1:
        st.subheader("📋 All Categories")
        st.info("💡 **Tip:** Note the Category ID for each category. You'll need these IDs when importing expenses from Excel.")

        try:
            categories = api.get_categories()

            if not categories:
                st.info("No categories found. Please create a category first.")
            else:
                # Display categories in a table-like format with ID prominently shown
                for idx, category in enumerate(categories):
                    with st.container():
                        col_id, col_info, col_edit, col_delete = st.columns([1, 4, 1, 1])

                        with col_id:
                            category_id = category.get("id", "N/A")
                            # Display ID in a prominent badge-like style
                            st.markdown(
                                f"""
                                <div style="
                                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                    border-radius: 8px;
                                    padding: 16px;
                                    text-align: center;
                                    margin-top: 8px;
                                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                                ">
                                    <div style="font-size: 11px; color: rgba(255,255,255,0.9); margin-bottom: 6px; text-transform: uppercase; letter-spacing: 1px;">Category ID</div>
                                    <div style="font-size: 24px; font-weight: bold; color: #ffffff;">{category_id}</div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                            # Display ID in code format for easy selection
                            st.code(str(category_id), language=None)

                        with col_info:
                            icon = category.get("icon", "📁")
                            name = category.get("name", "Unknown")
                            description = category.get("description", "")
                            st.markdown(f"### {icon} {name}")
                            if description:
                                st.caption(description)
                            # Show ID again in smaller text for reference
                            st.caption(f"🔢 Category ID: **{category_id}** (Use this ID in Excel import)")

                        with col_edit:
                            if st.button("✏️ Edit", key=f"edit_{category['id']}", use_container_width=True):
                                st.session_state["editing_category_id"] = category["id"]
                                st.rerun()

                        with col_delete:
                            if st.button("🗑️ Delete", key=f"delete_{category['id']}", type="primary", use_container_width=True):
                                st.session_state["deleting_category_id"] = category["id"]
                                st.rerun()

                        if idx < len(categories) - 1:
                            st.divider()

                # Handle edit
                if "editing_category_id" in st.session_state:
                    category_id = st.session_state["editing_category_id"]
                    category = next((c for c in categories if c["id"] == category_id), None)

                    if category:
                        st.divider()
                        st.subheader("✏️ Edit Category")

                        updated_data = category_form(category_data=category)

                        if updated_data:
                            try:
                                api.update_category(category_id, updated_data)
                                st.success("✅ Category updated successfully!")
                                del st.session_state["editing_category_id"]
                                st.rerun()
                            except Exception as e:
                                error_msg = str(e)
                                if "409" in error_msg or "already exists" in error_msg.lower():
                                    st.error("⚠️ A category with this name already exists.")
                                else:
                                    st.error(f"❌ Update failed: {error_msg}")
                                FrontendLogger.error("Failed to update category", error=e)

                        if st.button("❌ Cancel Edit"):
                            del st.session_state["editing_category_id"]
                            st.rerun()

                # Handle delete
                if "deleting_category_id" in st.session_state:
                    category_id = st.session_state["deleting_category_id"]
                    category = next((c for c in categories if c["id"] == category_id), None)

                    if category:
                        st.divider()
                        st.warning(f"⚠️ Are you sure you want to delete category '{category.get('name')}'?")
                        st.write("**Note:** This action cannot be undone. If this category has expenses, deletion will fail.")

                        col1, col2 = st.columns(2)

                        with col1:
                            if st.button("✅ Yes, Delete", type="primary", use_container_width=True):
                                try:
                                    api.delete_category(category_id)
                                    st.success("✅ Category deleted successfully!")
                                    del st.session_state["deleting_category_id"]
                                    st.rerun()
                                except Exception as e:
                                    error_msg = str(e)
                                    if "has expenses" in error_msg.lower() or "409" in error_msg:
                                        st.error("⚠️ Cannot delete category that has expenses. Please delete or reassign expenses first.")
                                    else:
                                        st.error(f"❌ Delete failed: {error_msg}")
                                    FrontendLogger.error("Failed to delete category", error=e)

                        with col2:
                            if st.button("❌ Cancel", use_container_width=True):
                                del st.session_state["deleting_category_id"]
                                st.rerun()

        except Exception as e:
            st.error(f"Error loading categories: {str(e)}")
            FrontendLogger.error("Failed to load categories", error=e)

    with tab2:
        st.subheader("➕ Add New Category")

        form_data = category_form()

        if form_data:
            try:
                result = api.create_category(form_data)
                st.success(f"✅ Category '{result.get('name')}' created successfully!")
                st.balloons()
                st.rerun()
            except Exception as e:
                error_msg = str(e)
                if "409" in error_msg or "already exists" in error_msg.lower():
                    st.error("⚠️ A category with this name already exists. Please choose a different name.")
                else:
                    st.error(f"❌ Failed to create category: {error_msg}")
                FrontendLogger.error("Failed to create category", error=e)


if __name__ == "__main__":
    render()
