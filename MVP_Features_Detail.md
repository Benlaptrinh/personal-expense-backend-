# DANH SÁCH FEATURES MVP - ỨNG DỤNG QUẢN LÝ CHI TIÊU CÁ NHÂN

## 🎯 MỤC TIÊU MVP
Xây dựng ứng dụng quản lý chi tiêu cá nhân với đầy đủ CRUD operations, thống kê, visualization và demo được trong 2 tuần.

---

## 📋 FEATURES CORE (BẮT BUỘC)

### 1. QUẢN LÝ CHI TIÊU (EXPENSE MANAGEMENT)

#### 1.1. Thêm Khoản Chi Tiêu
**Priority:** Critical
**Mô tả:** 
- Form nhập liệu với các trường: Số tiền, Danh mục, Ngày tháng, Mô tả
- Validation: Số tiền phải > 0, Ngày không được ở tương lai
- Exception handling: Xử lý lỗi nhập liệu sai format

**Technical:**
```python
class Expense(BaseModel):
    amount: float = Field(gt=0)  # > 0
    category_id: int
    date: date
    description: str = Field(max_length=200)
    
    @validator('date')
    def validate_date(cls, v):
        if v > date.today():
            raise ValueError('Date cannot be in the future')
        return v
```

**Streamlit UI:**
- `st.number_input()` cho amount
- `st.selectbox()` cho category
- `st.date_input()` cho date
- `st.text_area()` cho description

---

#### 1.2. Xem Danh Sách Chi Tiêu
**Priority:** Critical
**Mô tả:**
- Hiển thị tất cả khoản chi dưới dạng bảng
- Filters: Theo danh mục, theo khoảng thời gian
- Sort: Theo ngày, theo số tiền

**Technical:**
```python
# FastAPI endpoint
@router.get("/expenses")
async def get_expenses(
    category_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Expense)
    if category_id:
        query = query.filter(Expense.category_id == category_id)
    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
    return query.all()
```

**Streamlit UI:**
- `st.dataframe()` với interactive filtering
- `st.date_input()` cho date range picker

---

#### 1.3. Sửa Khoản Chi Tiêu
**Priority:** High
**Mô tả:**
- Select expense từ danh sách
- Form edit với data đã điền sẵn
- Update vào database

**Streamlit UI:**
- `st.selectbox()` để chọn expense
- `st.form()` để edit
- `st.button()` để submit

---

#### 1.4. Xóa Khoản Chi Tiêu
**Priority:** High
**Mô tả:**
- Chọn expense để xóa
- Confirm dialog trước khi xóa
- Soft delete hoặc hard delete

**Technical:**
```python
# FastAPI endpoint
@router.delete("/expenses/{expense_id}")
async def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db)
):
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return {"message": "Expense deleted successfully"}
```

**Streamlit UI:**
- `st.button()` với confirmation
- `st.warning()` trước khi xóa

---

### 2. QUẢN LÝ DANH MỤC (CATEGORY MANAGEMENT)

#### 2.1. Danh Sách Danh Mục Mặc Định
**Priority:** Critical
**Mô tả:**
- 5-8 danh mục cơ bản: Ăn uống, Di chuyển, Giải trí, Học tập, Mua sắm, Y tế, Hóa đơn, Khác
- Mỗi category có icon và màu sắc riêng

**Technical:**
```python
class Category(BaseModel):
    id: int
    name: str
    icon: str  # emoji or icon name
    color: str  # hex color code
    
DEFAULT_CATEGORIES = [
    Category(id=1, name="Ăn uống", icon="🍔", color="#FF6B6B"),
    Category(id=2, name="Di chuyển", icon="🚗", color="#4ECDC4"),
    Category(id=3, name="Giải trí", icon="🎮", color="#95E1D3"),
    # ...
]
```

---

#### 2.2. Thêm/Sửa/Xóa Danh Mục (Optional)
**Priority:** Medium
**Mô tả:**
- User có thể tự tạo category mới
- Không được xóa category còn có expense

---

### 3. THỐNG KÊ & BÁO CÁO (STATISTICS & REPORTS)

#### 3.1. Tổng Chi Tiêu
**Priority:** Critical
**Mô tả:**
- Tổng chi tiêu tất cả
- Tổng chi tiêu theo tháng
- Tổng chi tiêu theo danh mục

**Technical:**
```python
def get_total_expenses(db: Session, start_date: date = None, end_date: date = None):
    query = db.query(func.sum(Expense.amount))
    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
    return query.scalar() or 0

def get_expenses_by_category(db: Session, start_date: date, end_date: date):
    return db.query(
        Category.name,
        func.sum(Expense.amount).label('total')
    ).join(Expense).filter(
        Expense.date.between(start_date, end_date)
    ).group_by(Category.name).all()
```

**Streamlit UI:**
- `st.metric()` để hiển thị tổng
- Cards với số lớn và màu sắc

---

#### 3.2. Biểu Đồ Tròn (Pie Chart)
**Priority:** High
**Mô tả:**
- Phần trăm chi tiêu theo từng danh mục
- Interactive với hover tooltips

**Technical:**
```python
import plotly.express as px

def create_pie_chart(category_data):
    df = pd.DataFrame(category_data, columns=['Category', 'Amount'])
    fig = px.pie(
        df, 
        values='Amount', 
        names='Category',
        title='Chi Tiêu Theo Danh Mục',
        hole=0.3  # donut chart
    )
    return fig
```

**Streamlit UI:**
- `st.plotly_chart(fig, use_container_width=True)`

---

#### 3.3. Biểu Đồ Đường (Line Chart)
**Priority:** Medium
**Mô tả:**
- Xu hướng chi tiêu theo thời gian
- Daily, Weekly, Monthly view

**Technical:**
```python
def create_line_chart(expenses_df):
    daily_expenses = expenses_df.groupby('date')['amount'].sum().reset_index()
    
    fig = px.line(
        daily_expenses,
        x='date',
        y='amount',
        title='Xu Hướng Chi Tiêu Theo Thời Gian',
        markers=True
    )
    return fig
```

---

#### 3.4. Báo Cáo Tháng
**Priority:** High
**Mô tả:**
- Tổng hợp chi tiêu theo từng tháng
- So sánh với tháng trước
- Top 5 danh mục chi nhiều nhất

**Streamlit UI:**
- `st.selectbox()` để chọn tháng
- `st.dataframe()` hiển thị summary table

---

### 4. IMPORT/EXPORT DỮ LIỆU (FILE OPERATIONS)

#### 4.1. Export CSV
**Priority:** High
**Mô tả:**
- Xuất tất cả chi tiêu ra file CSV
- Cho phép chọn date range

**Technical:**
```python
import pandas as pd

def export_to_csv(expenses: List[Expense], filename: str):
    df = pd.DataFrame([e.dict() for e in expenses])
    df.to_csv(filename, index=False)
    return filename
```

**Streamlit UI:**
```python
csv = df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Tải xuống CSV",
    data=csv,
    file_name=f'chi_tieu_{date.today()}.csv',
    mime='text/csv'
)
```

---

#### 4.2. Import CSV
**Priority:** High
**Mô tả:**
- Upload CSV file và import vào database
- Validation và error handling
- Show preview trước khi import

**Technical:**
```python
def import_from_csv(file, db: Session):
    try:
        df = pd.read_csv(file)
        
        # Validate columns
        required_cols = ['amount', 'category', 'date', 'description']
        if not all(col in df.columns for col in required_cols):
            raise ValueError("Missing required columns")
        
        # Validate data types
        df['amount'] = pd.to_numeric(df['amount'])
        df['date'] = pd.to_datetime(df['date'])
        
        # Insert to database
        expenses = []
        for _, row in df.iterrows():
            expense = Expense(**row.to_dict())
            expenses.append(expense)
        
        db.add_all(expenses)
        db.commit()
        return len(expenses)
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
```

**Streamlit UI:**
```python
uploaded_file = st.file_uploader("Chọn file CSV", type=['csv'])
if uploaded_file:
    df_preview = pd.read_csv(uploaded_file)
    st.dataframe(df_preview.head())
    
    if st.button("Import"):
        # Call API to import
        st.success(f"Đã import {len(df_preview)} khoản chi tiêu")
```

---

#### 4.3. Export Excel (Optional)
**Priority:** Medium
**Mô tả:**
- Xuất ra file Excel với multiple sheets
- Sheet 1: All expenses
- Sheet 2: Summary by category
- Sheet 3: Monthly summary

**Technical:**
```python
import openpyxl
from openpyxl.styles import Font, PatternFill

def export_to_excel(expenses: List[Expense], filename: str):
    writer = pd.ExcelWriter(filename, engine='openpyxl')
    
    # Sheet 1: All expenses
    df_expenses = pd.DataFrame([e.dict() for e in expenses])
    df_expenses.to_excel(writer, sheet_name='All Expenses', index=False)
    
    # Sheet 2: By category
    df_category = df_expenses.groupby('category')['amount'].sum()
    df_category.to_excel(writer, sheet_name='By Category')
    
    # Sheet 3: By month
    df_expenses['month'] = pd.to_datetime(df_expenses['date']).dt.to_period('M')
    df_monthly = df_expenses.groupby('month')['amount'].sum()
    df_monthly.to_excel(writer, sheet_name='Monthly')
    
    writer.close()
    return filename
```

---

### 5. XỬ LÝ NGOẠI LỆ (EXCEPTION HANDLING)

#### 5.1. Database Exceptions
**Priority:** High
**Mô tả:**
- Handle connection errors
- Handle constraint violations
- Handle not found errors

**Technical:**
```python
from sqlalchemy.exc import IntegrityError, OperationalError

try:
    db.add(expense)
    db.commit()
except IntegrityError as e:
    db.rollback()
    raise HTTPException(status_code=400, detail="Duplicate entry")
except OperationalError as e:
    db.rollback()
    raise HTTPException(status_code=503, detail="Database unavailable")
```

---

#### 5.2. File Operation Exceptions
**Priority:** High
**Mô tả:**
- File not found
- Permission denied
- Invalid format

**Technical:**
```python
def read_csv_file(filepath: str):
    try:
        df = pd.read_csv(filepath)
        return df
    except FileNotFoundError:
        st.error("Không tìm thấy file")
    except pd.errors.EmptyDataError:
        st.error("File rỗng")
    except Exception as e:
        st.error(f"Lỗi đọc file: {str(e)}")
```

---

#### 5.3. Validation Exceptions
**Priority:** High
**Mô tả:**
- Invalid amount (negative, zero, too large)
- Invalid date (future, invalid format)
- Missing required fields

**Technical:**
```python
from pydantic import BaseModel, validator, Field

class ExpenseCreate(BaseModel):
    amount: float = Field(gt=0, le=1000000000)
    category_id: int
    date: date
    description: str = Field(min_length=1, max_length=200)
    
    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Số tiền phải lớn hơn 0')
        if v > 1000000000:
            raise ValueError('Số tiền quá lớn')
        return v
    
    @validator('date')
    def validate_date(cls, v):
        if v > date.today():
            raise ValueError('Ngày không được ở tương lai')
        return v
```

---

## 🎨 FEATURES BONUS (NẾU CÒN THỜI GIAN)

### 6. ĐẶT NGÂN SÁCH (BUDGET TRACKING)
**Priority:** Low
**Mô tả:**
- Đặt ngân sách hàng tháng
- Warning khi vượt ngân sách
- Progress bar hiển thị % đã chi

---

### 7. MULTI-USER SUPPORT
**Priority:** Low
**Mô tả:**
- Authentication (đơn giản)
- Mỗi user có data riêng

---

### 8. RECURRING EXPENSES
**Priority:** Low
**Mô tả:**
- Đánh dấu chi phí định kỳ (hóa đơn điện, nước, etc.)
- Auto-generate mỗi tháng

---

## 📊 DEMO REQUIREMENTS

### Sample Data
- Tối thiểu 50-100 expense records
- Cover tất cả categories
- Span qua 3-6 tháng

### Screenshots Needed
1. Homepage với overview
2. Add expense form
3. Expense list với filters
4. Statistics dashboard với charts
5. Export/Import UI
6. Error handling examples

### Video Demo (5-7 phút)
1. Intro (30s)
2. Add expense (1 min)
3. View và filter (1 min)
4. Statistics và charts (2 min)
5. Export/Import (1 min)
6. Exception handling (30s)
7. Outro (30s)

---

## 🏗️ TECHNICAL ARCHITECTURE

### Backend (FastAPI)
```
backend/
├── main.py                 # FastAPI app
├── models.py              # Pydantic models
├── database.py            # Database connection
├── crud.py                # CRUD operations
├── routers/
│   ├── expenses.py        # Expense endpoints
│   └── categories.py      # Category endpoints
├── services/
│   ├── statistics.py      # Statistics calculations
│   └── file_operations.py # Import/Export
└── utils/
    └── exceptions.py      # Custom exceptions
```

### Frontend (Streamlit)
```
frontend/
├── app.py                 # Main entry point
├── pages/
│   ├── 1_Add_Expense.py
│   ├── 2_View_Expenses.py
│   ├── 3_Statistics.py
│   └── 4_Settings.py
├── components/
│   ├── charts.py          # Chart components
│   └── forms.py           # Reusable forms
└── utils/
    └── api_client.py      # FastAPI client
```

### Database (SQLite)
```sql
CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    icon TEXT,
    color TEXT
);

CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL CHECK(amount > 0),
    category_id INTEGER NOT NULL,
    date DATE NOT NULL,
    description TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE INDEX idx_expense_date ON expenses(date);
CREATE INDEX idx_expense_category ON expenses(category_id);
```

---

## 📦 TECH STACK

### Backend
- FastAPI 0.104+
- SQLAlchemy 2.0+
- Pydantic 2.0+
- pandas 2.0+
- openpyxl (for Excel)

### Frontend
- Streamlit 1.28+
- plotly 5.17+
- matplotlib 3.7+ (backup)
- requests/httpx

### Database
- SQLite 3 (development)
- PostgreSQL (optional for production)

### DevOps
- pytest (testing)
- black (formatting)
- ruff (linting)
- Docker (optional)

---

## ✅ DEFINITION OF DONE

Một feature được coi là "done" khi:
1. ✅ Code implemented và tested
2. ✅ Có docstrings
3. ✅ Pass all unit tests
4. ✅ UI hoạt động mượt mà
5. ✅ Error handling hoàn chỉnh
6. ✅ Screenshots chụp được
7. ✅ Có trong báo cáo

---

## 📈 SUCCESS METRICS

### Technical Metrics
- ✅ 100% CRUD operations hoạt động
- ✅ Response time < 1s cho mọi operations
- ✅ Handle được 1000+ records mà không lag
- ✅ Zero crashes trong demo

### Documentation Metrics
- ✅ Báo cáo 50-60 trang
- ✅ 15-20 slides thuyết trình
- ✅ 20+ screenshots
- ✅ Code có docstrings đầy đủ

### Demo Metrics
- ✅ Demo video 5-7 phút
- ✅ Cover tất cả features core
- ✅ Show được exception handling
- ✅ Backup plan nếu live demo fail
