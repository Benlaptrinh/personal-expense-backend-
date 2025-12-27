import sys
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date

import pandas as pd
import streamlit as st

from components.forms import date_range_filter
from utils.api_client import ExpenseAPIClient
from utils.auth import require_auth
from utils.logger import FrontendLogger

st.set_page_config(page_title="Import/Export", page_icon="📁", layout="wide")


@require_auth
def render() -> None:
    st.title("📁 Import / Export")
    FrontendLogger.info("Import/Export page loaded")

    api = ExpenseAPIClient()

    # Export section
    st.subheader("📤 Export Expenses")

    col1, col2 = st.columns([2, 1])

    with col1:
        start_date, end_date = date_range_filter(default_days=30)

    with col2:
        st.write("")
        st.write("")

    # Export buttons
    col_export1, col_export2 = st.columns(2)

    with col_export1:
        try:
            csv_data = api.export_csv(start_date=start_date, end_date=end_date)
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"expenses_{date.today().isoformat()}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"Error exporting CSV: {str(e)}")
            FrontendLogger.error("CSV export failed", error=e)

    with col_export2:
        try:
            excel_data = api.export_excel(start_date=start_date, end_date=end_date)
            st.download_button(
                label="📥 Download Excel",
                data=excel_data,
                file_name=f"expenses_{date.today().isoformat()}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"Error exporting Excel: {str(e)}")
            FrontendLogger.error("Excel export failed", error=e)
            st.info("Note: Excel export requires openpyxl library on the backend")

    st.divider()

    # Import section
    st.subheader("📥 Import Expenses")

    # File type selector
    import_type = st.radio(
        "Select file type",
        options=["CSV", "Excel"],
        horizontal=True,
        help="Choose whether to import from CSV or Excel file",
    )

    # File uploader based on type
    if import_type == "CSV":
        uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])
        file_type = "CSV"
        expected_format = """
        **Expected CSV format:**
        - amount (required): Expense amount
        - category_id (required): Category ID
        - date (required): Date in YYYY-MM-DD format
        - description (required): Expense description
        - is_recurring (optional): true/false
        """
    else:
        # Excel import section with template download
        col_template, col_upload = st.columns([1, 2])
        
        with col_template:
            st.write("**📥 Download Template**")
            try:
                template_data = api.download_excel_template()
                st.download_button(
                    label="📄 Download Excel Template",
                    data=template_data,
                    file_name="expense_import_template.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    help="Download template with headers and example data",
                )
            except Exception as e:
                st.error(f"Error downloading template: {str(e)}")
                FrontendLogger.error("Template download failed", error=e)
        
        with col_upload:
            uploaded_file = st.file_uploader("Upload Excel file", type=["xlsx", "xls"])
        
        file_type = "Excel"
        expected_format = """
        **Expected Excel format:**
        - Required columns: Amount, Category ID, Date, Description
        - Optional column: Is Recurring (Yes/No)
        - Date format: YYYY-MM-DD (e.g., 2025-12-27) or Excel date format
        - Amount: Must be positive number (in VND)
        - Category ID: Must be a valid category ID (see template for available categories)
        - Description: Required, max 200 characters
        - Date: Cannot be in the future
        """

    if uploaded_file:
        # Read file content once and reuse for both preview and import
        try:
            # Read file content as bytes first
            file_content = uploaded_file.read()
            
            # Reset file pointer for pandas (create BytesIO from content)
            file_buffer = BytesIO(file_content)
            
            # Preview
            if import_type == "CSV":
                df = pd.read_csv(file_buffer)
            else:
                # Read Excel file
                df = pd.read_excel(file_buffer, engine="openpyxl")

            st.write(f"**Preview of uploaded {file_type} file:**")
            st.dataframe(df.head(10), width='stretch')

            st.write(f"**Total rows:** {len(df)}")

            # Show expected columns
            st.info(expected_format)

            import_button_label = f"📥 Import {file_type}"
            if st.button(import_button_label, type="primary", use_container_width=True):
                try:
                    # Use the file_content we already read (no need to read again)
                    if import_type == "CSV":
                        result = api.import_csv(file_content, uploaded_file.name)
                    else:
                        result = api.import_excel(file_content, uploaded_file.name)

                    imported_count = result.get("imported", 0)
                    failed_count = result.get("failed", 0)
                    errors = result.get("errors", [])

                    if imported_count > 0:
                        st.success(f"✅ Successfully imported {imported_count} expenses!")

                    if failed_count > 0:
                        st.warning(f"⚠️ Failed to import {failed_count} expenses")

                    if errors:
                        with st.expander("See import errors"):
                            for error in errors:
                                st.error(str(error))

                    FrontendLogger.info(
                        f"{file_type} import completed", {"imported": imported_count, "failed": failed_count}
                    )

                except Exception as e:
                    error_msg = str(e)
                    if "422" in error_msg or "validation" in error_msg.lower():
                        st.error(f"❌ {file_type} validation error. Please check the file format.")
                    else:
                        st.error(f"❌ Import failed: {error_msg}")
                    FrontendLogger.error(f"{file_type} import failed", error=e)

        except Exception as e:
            error_msg = str(e)
            if "openpyxl" in error_msg.lower() and import_type == "Excel":
                st.error(f"Error reading Excel file: {error_msg}")
                st.info("Note: Excel import requires openpyxl library. Install it with: pip install openpyxl")
            else:
                st.error(f"Error reading {file_type} file: {str(e)}")
            FrontendLogger.error(f"{file_type} file read error", error=e)


if __name__ == "__main__":
    render()
