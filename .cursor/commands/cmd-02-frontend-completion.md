# CURSOR AI COMMAND #2: FRONTEND COMPLETION

## 🎯 MỤC TIÊU
Hoàn thiện Streamlit Frontend với tất cả trang cần thiết cho MVP:
- Homepage với overview & quick stats
- Add Expense page với form validation
- View/Edit/Delete Expenses page với filters
- Statistics Dashboard với interactive charts
- Category Management page
- Import/Export UI
- API Client integration

---

## 📋 CONTEXT DỰ ÁN

**Tech Stack:**
- Streamlit 1.28+
- Plotly 5.17+ (interactive charts)
- pandas (data manipulation)
- httpx hoặc requests (API calls)
- python-dateutil (date handling)

**Cấu trúc hiện tại:**
```
frontend/
├── app.py                  # ✅ Entry point đã có (skeleton)
├── pages/                  # ❌ CẦN HOÀN THIỆN
│   ├── 1_📊_Dashboard.py
│   ├── 2_➕_Add_Expense.py
│   ├── 3_📝_View_Expenses.py
│   ├── 4_📈_Statistics.py
│   ├── 5_🏷️_Categories.py
│   └── 6_📁_Import_Export.py
├── components/             # ❌ CẦN TẠO
│   ├── charts.py
│   ├── forms.py
│   └── tables.py
└── utils/                  # ❌ CẦN TẠO
    ├── api_client.py
    ├── auth.py
    └── formatters.py
```

**Backend API Endpoints (đã có sau Command #1):**
```
POST   /api/v1/auth/login                    # Login to get token
POST   /api/v1/expenses                       # Create expense
GET    /api/v1/expenses                       # List expenses (với filters)
PUT    /api/v1/expenses/{id}                  # Update expense
DELETE /api/v1/expenses/{id}                  # Delete expense
GET    /api/v1/categories                     # List categories
POST   /api/v1/categories                     # Create category
GET    /api/v1/statistics/by-category         # Expense by category
GET    /api/v1/statistics/monthly/{year}/{month}  # Monthly report
GET    /api/v1/statistics/trend               # Daily trend
POST   /api/v1/files/import-csv               # Import CSV
GET    /api/v1/files/export-csv               # Export CSV
GET    /api/v1/files/export-excel             # Export Excel
```

**Streamlit Config (đã có):**
```toml
# .streamlit/config.toml
[server]
runOnSave = true
fileWatcherType = "auto"

[runner]
fastReruns = true
```

---

## 🔨 TASKS CẦN LÀM

### TASK 1: API Client Module (I001 - QUAN TRỌNG NHẤT)

**File cần tạo: `frontend/utils/api_client.py`**

```python
"""
API Client để giao tiếp với FastAPI Backend.

Class ExpenseAPIClient với các methods:

# Authentication
- login(username: str, password: str) -> dict
- logout() -> None

# Expenses
- create_expense(data: dict) -> dict
- get_expenses(category_id=None, start_date=None, end_date=None) -> list[dict]
- update_expense(expense_id: int, data: dict) -> dict
- delete_expense(expense_id: int) -> bool

# Categories
- get_categories() -> list[dict]
- create_category(data: dict) -> dict
- delete_category(category_id: int) -> bool

# Statistics
- get_stats_by_category(start_date=None, end_date=None) -> dict
- get_monthly_report(year: int, month: int) -> dict
- get_trend(start_date: date, end_date: date) -> list[dict]

# Files
- import_csv(file) -> dict
- export_csv(start_date=None, end_date=None) -> bytes
- export_excel(start_date=None, end_date=None) -> bytes

Implementation notes:
- Sử dụng httpx.AsyncClient hoặc requests
- Store JWT token trong st.session_state
- Base URL từ environment variable hoặc default "http://localhost:8000"
- Exception handling cho network errors
- Automatic token refresh nếu expired

Sample implementation:
```python
import httpx
import streamlit as st
from typing import Optional

class ExpenseAPIClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.token = st.session_state.get("access_token")
    
    def _get_headers(self) -> dict:
        if not self.token:
            return {}
        return {"Authorization": f"Bearer {self.token}"}
    
    def login(self, username: str, password: str) -> dict:
        response = httpx.post(
            f"{self.base_url}/api/v1/auth/login",
            data={"username": username, "password": password}
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            st.session_state["access_token"] = self.token
            st.session_state["user"] = data.get("user", {})
            return data
        else:
            raise Exception(f"Login failed: {response.text}")
    
    def get_expenses(self, category_id=None, start_date=None, end_date=None):
        params = {}
        if category_id:
            params["category_id"] = category_id
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        
        response = httpx.get(
            f"{self.base_url}/api/v1/expenses",
            headers=self._get_headers(),
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    # ... implement other methods tương tự
```
"""
```

**File cần tạo: `frontend/utils/auth.py`**

```python
"""
Authentication utilities cho Streamlit.

Functions:
- check_authentication() -> bool
  Check if user is logged in (có token trong session_state)

- require_auth(func)
  Decorator để protect pages, redirect to login if not authenticated

- login_page()
  Render login form

- logout()
  Clear session state and redirect

Sample usage:
```python
from utils.auth import require_auth

@require_auth
def protected_page():
    st.write("This page requires login")
```
"""
```

---

### TASK 2: Reusable Components

**File cần tạo: `frontend/components/charts.py`**

```python
"""
Reusable chart components sử dụng Plotly.

Functions:
1. create_pie_chart(data: dict, title: str) -> plotly.graph_objects.Figure
   Input: {"category_name": amount, ...}
   Output: Donut chart với colors

2. create_line_chart(data: list[dict], title: str) -> plotly.graph_objects.Figure
   Input: [{"date": "2024-12-01", "total": 100}, ...]
   Output: Line chart với markers

3. create_bar_chart(data: dict, title: str, orientation='v') -> plotly.graph_objects.Figure
   Input: {"category": amount}
   Output: Bar chart

4. create_heatmap_calendar(data: list[dict]) -> plotly.graph_objects.Figure
   Input: [{"date": "2024-12-01", "total": 100}, ...]
   Output: Calendar heatmap

Sample implementation:
```python
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def create_pie_chart(data: dict, title: str = "Expense by Category"):
    df = pd.DataFrame(list(data.items()), columns=['Category', 'Amount'])
    
    fig = px.pie(
        df,
        values='Amount',
        names='Category',
        title=title,
        hole=0.4,  # Donut chart
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Amount: %{value:,.0f} VND<br>Percent: %{percent}<extra></extra>'
    )
    
    fig.update_layout(
        showlegend=True,
        height=400,
        margin=dict(t=50, b=50, l=50, r=50)
    )
    
    return fig

def create_line_chart(data: list[dict], title: str = "Expense Trend"):
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    
    fig = px.line(
        df,
        x='date',
        y='total',
        title=title,
        markers=True,
        labels={'total': 'Amount (VND)', 'date': 'Date'}
    )
    
    fig.update_traces(
        line=dict(color='#FF6B6B', width=3),
        marker=dict(size=8)
    )
    
    fig.update_layout(
        hovermode='x unified',
        height=400
    )
    
    return fig
```
"""
```

**File cần tạo: `frontend/components/forms.py`**

```python
"""
Reusable form components.

Functions:
1. expense_form(categories: list[dict], expense_data: dict = None) -> dict | None
   Render form thêm/sửa expense
   Return submitted data hoặc None

2. category_form(category_data: dict = None) -> dict | None
   Render form thêm/sửa category

3. date_range_filter() -> tuple[date, date]
   Render date range picker
   Return (start_date, end_date)

Sample implementation:
```python
import streamlit as st
from datetime import date, timedelta

def expense_form(categories: list[dict], expense_data: dict = None):
    '''
    Render expense form.
    
    Args:
        categories: List of category dicts with 'id', 'name', 'icon'
        expense_data: Existing expense data for editing (optional)
    
    Returns:
        dict with form data if submitted, else None
    '''
    with st.form("expense_form", clear_on_submit=True):
        st.subheader("📝 Expense Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            amount = st.number_input(
                "Amount (VND)",
                min_value=0.0,
                value=float(expense_data.get("amount", 0)) if expense_data else 0.0,
                step=1000.0,
                format="%.2f"
            )
            
            expense_date = st.date_input(
                "Date",
                value=expense_data.get("date", date.today()) if expense_data else date.today(),
                max_value=date.today()
            )
        
        with col2:
            category_options = {f"{c['icon']} {c['name']}": c['id'] for c in categories}
            selected_category = st.selectbox(
                "Category",
                options=list(category_options.keys()),
                index=0
            )
            
            is_recurring = st.checkbox(
                "Recurring Expense",
                value=expense_data.get("is_recurring", False) if expense_data else False
            )
        
        description = st.text_area(
            "Description",
            value=expense_data.get("description", "") if expense_data else "",
            max_chars=200,
            height=100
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
                "is_recurring": is_recurring
            }
    
    return None

def date_range_filter(default_days=30):
    '''Date range picker with quick select options'''
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        start_date = st.date_input(
            "From",
            value=date.today() - timedelta(days=default_days)
        )
    
    with col2:
        end_date = st.date_input(
            "To",
            value=date.today()
        )
    
    with col3:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button("📅 This Month"):
            start_date = date.today().replace(day=1)
            end_date = date.today()
    
    return start_date, end_date
```
"""
```

**File cần tạo: `frontend/components/tables.py`**

```python
"""
Reusable table components.

Functions:
1. expenses_table(expenses: list[dict], editable=True) -> None
   Display expenses trong interactive table
   Có buttons Edit/Delete nếu editable=True

2. category_summary_table(data: list[dict]) -> None
   Display summary by category

Sample:
```python
import streamlit as st
import pandas as pd

def expenses_table(expenses: list[dict], editable=True):
    if not expenses:
        st.info("No expenses found")
        return
    
    df = pd.DataFrame(expenses)
    
    # Format columns
    df['amount'] = df['amount'].apply(lambda x: f"{x:,.0f} VND")
    df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
    
    # Display table
    st.dataframe(
        df[['date', 'category_name', 'amount', 'description']],
        use_container_width=True,
        hide_index=True
    )
    
    if editable:
        # Action buttons for each row
        selected_id = st.selectbox(
            "Select expense to edit/delete",
            options=[e['id'] for e in expenses],
            format_func=lambda x: next(e['description'] for e in expenses if e['id'] == x)
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✏️ Edit", use_container_width=True):
                st.session_state['editing_expense_id'] = selected_id
                st.rerun()
        
        with col2:
            if st.button("🗑️ Delete", use_container_width=True, type="primary"):
                st.session_state['deleting_expense_id'] = selected_id
```
"""
```

**File cần tạo: `frontend/utils/formatters.py`**

```python
"""
Formatting utilities.

Functions:
- format_currency(amount: float) -> str
  Format number as VND currency

- format_date(date_str: str) -> str
  Format ISO date to Vietnamese format

- format_percentage(value: float) -> str
  Format as percentage

- get_month_name_vietnamese(month: int) -> str
  Convert month number to Vietnamese name
"""
```

---

### TASK 3: Homepage / Dashboard (T017)

**File cần update: `frontend/app.py`**

```python
"""
Main homepage với:
- Welcome message
- Quick stats cards (Total expenses, This month, Categories count)
- Recent expenses table
- Quick charts (pie chart this month, line chart last 7 days)

Layout:
```python
import streamlit as st
from utils.api_client import ExpenseAPIClient
from utils.auth import check_authentication, login_page
from components.charts import create_pie_chart, create_line_chart
from datetime import date, timedelta

st.set_page_config(
    page_title="Personal Expense Manager",
    page_icon="💰",
    layout="wide"
)

# Check authentication
if not check_authentication():
    login_page()
    st.stop()

# Initialize API client
api = ExpenseAPIClient()

st.title("💰 Personal Expense Manager")
st.markdown("### Welcome back! Here's your expense overview")

# Quick Stats Row
col1, col2, col3, col4 = st.columns(4)

# Fetch stats
try:
    # Get this month data
    today = date.today()
    start_of_month = today.replace(day=1)
    
    month_expenses = api.get_expenses(start_date=start_of_month, end_date=today)
    total_this_month = sum(e['amount'] for e in month_expenses)
    
    # Get all time total
    all_expenses = api.get_expenses()
    total_all_time = sum(e['amount'] for e in all_expenses)
    
    # Get categories count
    categories = api.get_categories()
    
    with col1:
        st.metric("💵 Total (All Time)", f"{total_all_time:,.0f} VND")
    
    with col2:
        st.metric("📅 This Month", f"{total_this_month:,.0f} VND")
    
    with col3:
        st.metric("🏷️ Categories", len(categories))
    
    with col4:
        st.metric("📝 Expenses", len(month_expenses))
    
    st.divider()
    
    # Charts Row
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("📊 This Month by Category")
        # Get monthly stats
        month_stats = api.get_stats_by_category(
            start_date=start_of_month,
            end_date=today
        )
        if month_stats:
            pie_data = {item['category_name']: item['total'] for item in month_stats}
            fig = create_pie_chart(pie_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No expenses this month")
    
    with col_chart2:
        st.subheader("📈 Last 7 Days Trend")
        week_ago = today - timedelta(days=7)
        trend_data = api.get_trend(start_date=week_ago, end_date=today)
        if trend_data:
            fig = create_line_chart(trend_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No expenses in last 7 days")
    
    st.divider()
    
    # Recent Expenses
    st.subheader("📝 Recent Expenses (Last 10)")
    recent = sorted(all_expenses, key=lambda x: x['created_at'], reverse=True)[:10]
    if recent:
        from components.tables import expenses_table
        expenses_table(recent, editable=False)
    else:
        st.info("No expenses yet. Add your first expense!")

except Exception as e:
    st.error(f"Error loading dashboard: {str(e)}")
    st.info("Please check if backend is running")
```
"""
```

---

### TASK 4: Add Expense Page (T018)

**File cần tạo: `frontend/pages/2_➕_Add_Expense.py`**

```python
"""
Page để thêm expense mới.

Features:
- Form nhập expense
- Validation
- Success/Error messages
- Quick add recent categories

Layout:
```python
import streamlit as st
from utils.api_client import ExpenseAPIClient
from utils.auth import require_auth
from components.forms import expense_form

st.set_page_config(page_title="Add Expense", page_icon="➕", layout="wide")

@require_auth
def main():
    st.title("➕ Add New Expense")
    
    api = ExpenseAPIClient()
    
    # Get categories
    try:
        categories = api.get_categories()
        
        if not categories:
            st.warning("⚠️ No categories found. Please create categories first.")
            if st.button("Go to Categories"):
                st.switch_page("pages/5_🏷️_Categories.py")
            return
        
        # Render form
        form_data = expense_form(categories)
        
        if form_data:
            try:
                result = api.create_expense(form_data)
                st.success(f"✅ Expense added successfully! ID: {result['id']}")
                st.balloons()
                
                # Show added expense
                with st.expander("View added expense"):
                    st.json(result)
                
            except Exception as e:
                st.error(f"❌ Failed to add expense: {str(e)}")
    
    except Exception as e:
        st.error(f"Error loading categories: {str(e)}")

if __name__ == "__main__":
    main()
```
"""
```

---

### TASK 5: View/Edit Expenses Page (T019)

**File cần tạo: `frontend/pages/3_📝_View_Expenses.py`**

```python
"""
Page để xem, edit, delete expenses.

Features:
- Filters (date range, category)
- Expenses table
- Edit modal/form
- Delete confirmation
- Pagination (optional)

Sample structure:
```python
import streamlit as st
from utils.api_client import ExpenseAPIClient
from utils.auth import require_auth
from components.forms import expense_form, date_range_filter
from components.tables import expenses_table

st.set_page_config(page_title="View Expenses", page_icon="📝", layout="wide")

@require_auth
def main():
    st.title("📝 View & Manage Expenses")
    
    api = ExpenseAPIClient()
    
    # Filters
    st.subheader("🔍 Filters")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        start_date, end_date = date_range_filter(default_days=30)
    
    with col2:
        categories = api.get_categories()
        category_options = {"All": None} | {c['name']: c['id'] for c in categories}
        selected_category = st.selectbox(
            "Category",
            options=list(category_options.keys())
        )
    
    # Fetch expenses
    try:
        expenses = api.get_expenses(
            category_id=category_options[selected_category],
            start_date=start_date,
            end_date=end_date
        )
        
        st.write(f"Found {len(expenses)} expenses")
        
        if expenses:
            # Display table
            expenses_table(expenses, editable=True)
            
            # Handle edit
            if 'editing_expense_id' in st.session_state:
                expense_id = st.session_state['editing_expense_id']
                expense = next(e for e in expenses if e['id'] == expense_id)
                
                st.divider()
                st.subheader("✏️ Edit Expense")
                
                updated_data = expense_form(categories, expense_data=expense)
                
                if updated_data:
                    try:
                        api.update_expense(expense_id, updated_data)
                        st.success("Expense updated!")
                        del st.session_state['editing_expense_id']
                        st.rerun()
                    except Exception as e:
                        st.error(f"Update failed: {str(e)}")
                
                if st.button("Cancel Edit"):
                    del st.session_state['editing_expense_id']
                    st.rerun()
            
            # Handle delete
            if 'deleting_expense_id' in st.session_state:
                expense_id = st.session_state['deleting_expense_id']
                
                st.warning("⚠️ Are you sure you want to delete this expense?")
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("Yes, Delete", type="primary"):
                        try:
                            api.delete_expense(expense_id)
                            st.success("Expense deleted!")
                            del st.session_state['deleting_expense_id']
                            st.rerun()
                        except Exception as e:
                            st.error(f"Delete failed: {str(e)}")
                
                with col2:
                    if st.button("Cancel"):
                        del st.session_state['deleting_expense_id']
                        st.rerun()
        
        else:
            st.info("No expenses found with selected filters")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")

if __name__ == "__main__":
    main()
```
"""
```

---

### TASK 6: Statistics Dashboard (T020)

**File cần tạo: `frontend/pages/4_📈_Statistics.py`**

```python
"""
Statistics dashboard với interactive charts.

Features:
- Month selector
- Pie chart by category
- Line chart trend
- Bar chart comparison
- Summary metrics

Use all charts from components/charts.py
Call statistics APIs
"""
```

---

### TASK 7: Category Management (T021)

**File cần tạo: `frontend/pages/5_🏷️_Categories.py`**

```python
"""
Category management page.

Features:
- List all categories với icons/colors
- Add new category form
- Delete category (with warning if has expenses)
- Show expense count per category
"""
```

---

### TASK 8: Import/Export Page (T022)

**File cần tạo: `frontend/pages/6_📁_Import_Export.py`**

```python
"""
Import/Export functionality.

Features:
- CSV upload with preview
- Excel upload (optional)
- CSV download button
- Excel download button
- Import results display (success/failed counts)

Sample:
```python
import streamlit as st
from utils.api_client import ExpenseAPIClient

st.title("📁 Import / Export")

api = ExpenseAPIClient()

# Export section
st.subheader("📤 Export Expenses")

col1, col2 = st.columns(2)

with col1:
    start_date, end_date = date_range_filter()

with col2:
    st.write("")
    st.write("")
    
    if st.download_button(
        label="📥 Download CSV",
        data=api.export_csv(start_date, end_date),
        file_name=f"expenses_{date.today()}.csv",
        mime="text/csv"
    ):
        st.success("CSV downloaded!")
    
    if st.download_button(
        label="📥 Download Excel",
        data=api.export_excel(start_date, end_date),
        file_name=f"expenses_{date.today()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    ):
        st.success("Excel downloaded!")

st.divider()

# Import section
st.subheader("📥 Import Expenses")

uploaded_file = st.file_uploader("Upload CSV file", type=['csv'])

if uploaded_file:
    # Preview
    import pandas as pd
    df = pd.read_csv(uploaded_file)
    
    st.write("Preview:")
    st.dataframe(df.head())
    
    if st.button("Import"):
        result = api.import_csv(uploaded_file)
        st.success(f"Imported {result['success']} expenses")
        if result['failed'] > 0:
            st.warning(f"Failed: {result['failed']}")
            with st.expander("See errors"):
                st.json(result['errors'])
```
"""
```

---

## ✅ KIỂM TRA SAU KHI HOÀN THÀNH

1. **Start Frontend:**
```bash
./run_frontend.sh
# hoặc
uv run streamlit run frontend/app.py
```

2. **Test từng page:**
- Homepage: Quick stats hiển thị đúng
- Add Expense: Form validation hoạt động
- View Expenses: Filters, edit, delete đều ok
- Statistics: Charts render đẹp
- Categories: CRUD hoạt động
- Import/Export: Upload và download ok

3. **Test responsiveness:**
- Resize browser window
- Check mobile view

---

## 🎯 OUTPUT EXPECTED

Sau khi hoàn thành:

✅ **13 files mới/updated:**
- `frontend/utils/api_client.py`
- `frontend/utils/auth.py`
- `frontend/utils/formatters.py`
- `frontend/components/charts.py`
- `frontend/components/forms.py`
- `frontend/components/tables.py`
- `frontend/app.py` (updated)
- `frontend/pages/2_➕_Add_Expense.py`
- `frontend/pages/3_📝_View_Expenses.py`
- `frontend/pages/4_📈_Statistics.py`
- `frontend/pages/5_🏷️_Categories.py`
- `frontend/pages/6_📁_Import_Export.py`
- `frontend/pages/1_📊_Dashboard.py`

✅ **Full working UI:**
- Login system
- All CRUD operations
- Interactive charts
- File import/export
- Responsive design

---

## 💡 STREAMLIT BEST PRACTICES

1. **Use st.cache_data for API calls:**
```python
@st.cache_data(ttl=60)  # Cache for 60 seconds
def get_categories():
    api = ExpenseAPIClient()
    return api.get_categories()
```

2. **Session State for user data:**
```python
if 'user' not in st.session_state:
    st.session_state['user'] = None
```

3. **Use st.rerun() để refresh page after actions**

4. **Error handling everywhere:**
```python
try:
    data = api.get_data()
except Exception as e:
    st.error(f"Error: {str(e)}")
    st.stop()
```

---

**Ước tính thời gian:** 4-6 giờ (nhiều nhất, vì có nhiều UI)

**Next Step:** Sau khi Frontend xong, chuyển sang `CURSOR_COMMAND_03_TESTING_DEMO.md`