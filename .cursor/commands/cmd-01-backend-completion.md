# CURSOR AI COMMAND #1: BACKEND COMPLETION

## 🎯 MỤC TIÊU
Hoàn thiện các Backend APIs còn thiếu cho Personal Expense Management MVP:
- Category CRUD endpoints
- Statistics APIs (by category, monthly reports)
- Import/Export CSV functionality
- Exception handling đầy đủ

---

## 📋 CONTEXT DỰ ÁN

**Tech Stack:**
- FastAPI với async/await
- SQLAlchemy ORM (async)
- Pydantic v2 schemas
- PostgreSQL database
- JWT authentication (đã có)

**Cấu trúc hiện tại:**
```
src/app/
├── api/v1/
│   ├── expenses.py      # ✅ Đã có CRUD endpoints
│   └── categories.py    # ❌ CẦN TẠO MỚI
├── crud/
│   ├── crud_expense.py  # ✅ Đã có
│   └── crud_category.py # ❌ CẦN TẠO MỚI
├── schemas/
│   ├── expense.py       # ✅ Đã có
│   └── category.py      # ✅ Đã có (cần verify)
├── models/
│   └── expense.py       # ✅ Đã có Category, Expense models
└── services/
    ├── statistics.py    # ❌ CẦN TẠO MỚI
    └── file_service.py  # ❌ CẦN TẠO MỚI
```

**Models đã có (từ `src/app/models/expense.py`):**
```python
class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    icon: Mapped[str] = mapped_column(String(10))
    color: Mapped[str] = mapped_column(String(7))
    created_at: Mapped[datetime] = mapped_column(default=datetime.now(UTC))

class Expense(Base):
    __tablename__ = "expenses"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    date: Mapped[date]
    description: Mapped[str] = mapped_column(String(200))
    is_recurring: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now(UTC))
    updated_at: Mapped[datetime] = mapped_column(default=datetime.now(UTC), onupdate=datetime.now(UTC))
```

**Authentication dependency đã có:**
```python
from src.app.api.dependencies import UserDep, DbDep
# UserDep = JWT authenticated user dict
# DbDep = AsyncSession database dependency
```

---

## 🔨 TASKS CẦN LÀM

### TASK 1: Category CRUD Endpoints (T008)

**File cần tạo: `src/app/crud/crud_category.py`**

```python
"""
CRUD operations for Category model.
Tạo file này với các functions:
- create(): Tạo category mới
- get(): Lấy 1 category by ID
- list(): Lấy tất cả categories (có thể filter)
- update(): Cập nhật category
- delete(): Xóa category (check if has expenses first)
- get_by_name(): Lấy category theo tên
- get_with_expense_count(): Lấy categories kèm số lượng expenses

Lưu ý:
- Sử dụng async/await
- Follow pattern của crud_expense.py đã có
- Xử lý exception khi delete category còn có expenses
"""
```

**File cần tạo: `src/app/api/v1/categories.py`**

```python
"""
Category endpoints:

GET    /api/v1/categories          # List all categories
POST   /api/v1/categories          # Create new category
GET    /api/v1/categories/{id}     # Get category by ID
PUT    /api/v1/categories/{id}     # Update category
DELETE /api/v1/categories/{id}     # Delete category (check expenses first)

Mỗi endpoint cần:
- Sử dụng UserDep để verify authentication
- Return Pydantic schemas (CategoryRead, CategoryCreate, CategoryUpdate)
- Exception handling với HTTPException
- Docstrings rõ ràng

Sample endpoint:
@router.get("/", response_model=list[CategoryRead])
async def list_categories(
    db: DbDep,
    current_user: UserDep,
) -> list[CategoryRead]:
    '''Lấy tất cả categories'''
    categories = await crud_category.list(db)
    return [CategoryRead.model_validate(c) for c in categories]
```

**Cập nhật: `src/app/api/v1/__init__.py`**
```python
# Thêm categories router vào:
from .categories import router as categories_router
api_router.include_router(categories_router, prefix="/categories", tags=["categories"])
```

---

### TASK 2: Statistics Module (T012-T015)

**File cần tạo: `src/app/services/statistics.py`**

```python
"""
Statistics service cho expense analytics.

Cần implement các functions:

1. get_total_by_category(db, user_id, start_date, end_date) -> list[dict]
   Return: [{"category_name": str, "total": Decimal, "count": int, "percentage": float}, ...]

2. get_monthly_summary(db, user_id, year, month) -> dict
   Return: {
       "total": Decimal,
       "by_category": list[dict],
       "top_5_expenses": list[dict],
       "daily_totals": list[dict]
   }

3. get_daily_trend(db, user_id, start_date, end_date) -> list[dict]
   Return: [{"date": "2024-12-01", "total": Decimal}, ...]

4. get_expense_comparison(db, user_id, current_month, previous_month) -> dict
   Return: {
       "current_total": Decimal,
       "previous_total": Decimal,
       "change_percentage": float,
       "change_amount": Decimal
   }

Lưu ý:
- Sử dụng SQLAlchemy func.sum(), func.count()
- JOIN với Category để lấy tên
- Async functions
- Handle case không có data (return empty list/0)
"""
```

**File cần tạo: `src/app/api/v1/statistics.py`**

```python
"""
Statistics endpoints:

GET /api/v1/statistics/by-category       # Expense by category
GET /api/v1/statistics/monthly/{year}/{month}  # Monthly report
GET /api/v1/statistics/trend             # Daily trend (date range)
GET /api/v1/statistics/comparison        # Current vs previous month

Mỗi endpoint gọi service tương ứng từ statistics.py
Return data sẵn sàng cho frontend vẽ charts (Plotly format)
"""
```

**Cập nhật: `src/app/api/v1/__init__.py`**
```python
from .statistics import router as statistics_router
api_router.include_router(statistics_router, prefix="/statistics", tags=["statistics"])
```

---

### TASK 3: File Import/Export Service (T009-T010)

**File cần tạo: `src/app/services/file_service.py`**

```python
"""
File operations service cho import/export.

Functions cần có:

1. export_expenses_to_csv(db, user_id, start_date=None, end_date=None) -> BytesIO
   - Query expenses từ DB
   - Convert sang pandas DataFrame
   - Export to CSV in memory
   - Return BytesIO object

2. import_expenses_from_csv(db, user_id, file: UploadFile) -> dict
   - Read CSV file
   - Validate columns: amount, category_id, date, description
   - Validate data types
   - Bulk insert vào DB
   - Return: {"success": int, "failed": int, "errors": list}

3. export_expenses_to_excel(db, user_id, start_date=None, end_date=None) -> BytesIO
   - Tương tự CSV nhưng dùng openpyxl
   - Multiple sheets: All Expenses, By Category, Monthly Summary
   - Return BytesIO

Lưu ý:
- Sử dụng pandas.read_csv(), pandas.to_csv()
- Exception handling cho file format errors
- Validate category_id exists trước khi insert
- Validate amount > 0, date not in future
"""
```

**File cần tạo: `src/app/api/v1/files.py`**

```python
"""
File import/export endpoints:

POST /api/v1/files/import-csv          # Upload CSV file to import
GET  /api/v1/files/export-csv          # Download CSV of expenses
GET  /api/v1/files/export-excel        # Download Excel of expenses

Sample export endpoint:
@router.get("/export-csv")
async def export_csv(
    db: DbDep,
    current_user: UserDep,
    start_date: date | None = None,
    end_date: date | None = None,
):
    csv_file = await file_service.export_expenses_to_csv(
        db, current_user["id"], start_date, end_date
    )
    return StreamingResponse(
        csv_file,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=expenses_{date.today()}.csv"}
    )

Sample import endpoint:
@router.post("/import-csv")
async def import_csv(
    file: UploadFile,
    db: DbDep,
    current_user: UserDep,
):
    if not file.filename.endswith('.csv'):
        raise HTTPException(400, "File must be CSV")
    
    result = await file_service.import_expenses_from_csv(db, current_user["id"], file)
    return result
```

**Cập nhật: `src/app/api/v1/__init__.py`**
```python
from .files import router as files_router
api_router.include_router(files_router, prefix="/files", tags=["files"])
```

---

### TASK 4: Enhanced Exception Handling (T011)

**File cần tạo: `src/app/exceptions/expense_exceptions.py`**

```python
"""
Custom exceptions cho Expense Management.

class CategoryNotFoundException(Exception):
    pass

class CategoryHasExpensesException(Exception):
    pass

class InvalidCSVFormatException(Exception):
    pass

class ExpenseNotFoundException(Exception):
    pass

class InvalidDateException(Exception):
    pass

class InvalidAmountException(Exception):
    pass
"""
```

**Cập nhật các CRUD files:**
```python
# Trong crud_category.py:
async def delete(db: AsyncSession, category_id: int):
    # Check if category has expenses
    expense_count = await db.scalar(
        select(func.count(Expense.id)).where(Expense.category_id == category_id)
    )
    if expense_count > 0:
        raise CategoryHasExpensesException(
            f"Cannot delete category with {expense_count} expenses"
        )
    # Proceed with delete...

# Trong các API endpoints:
from src.app.exceptions.expense_exceptions import CategoryHasExpensesException

try:
    await crud_category.delete(db, category_id)
except CategoryHasExpensesException as e:
    raise HTTPException(status_code=400, detail=str(e))
```

---

## 📦 DEPENDENCIES CẦN THÊM (nếu chưa có)

Thêm vào `pyproject.toml`:
```toml
[project]
dependencies = [
    # ... existing dependencies
    "pandas>=2.0.0",
    "openpyxl>=3.1.0",  # For Excel export
]
```

Sau đó chạy: `uv sync`

---

## ✅ KIỂM TRA SAU KHI HOÀN THÀNH

1. **Test Category CRUD:**
```bash
# Start backend
docker compose up

# Test endpoints
curl -X GET http://localhost:8000/api/v1/categories \
  -H "Authorization: Bearer YOUR_TOKEN"
```

2. **Test Statistics:**
```bash
curl -X GET "http://localhost:8000/api/v1/statistics/by-category?start_date=2024-01-01&end_date=2024-12-31" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

3. **Test Export:**
```bash
curl -X GET "http://localhost:8000/api/v1/files/export-csv" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -o expenses.csv
```

4. **Verify Swagger UI:**
- Mở http://localhost:8000/docs
- Kiểm tra tất cả endpoints mới xuất hiện
- Test các endpoints trực tiếp trên Swagger

---

## 🎯 OUTPUT EXPECTED

Sau khi chạy xong command này, bạn sẽ có:

✅ **6 files mới:**
- `src/app/crud/crud_category.py`
- `src/app/api/v1/categories.py`
- `src/app/api/v1/statistics.py`
- `src/app/services/statistics.py`
- `src/app/services/file_service.py`
- `src/app/api/v1/files.py`
- `src/app/exceptions/expense_exceptions.py`

✅ **3 files được update:**
- `src/app/api/v1/__init__.py` (include new routers)
- `pyproject.toml` (add pandas, openpyxl)
- Các CRUD files với exception handling

✅ **Tất cả endpoints hoạt động:**
- Category CRUD: 5 endpoints
- Statistics: 4 endpoints
- Files: 3 endpoints

---

## 💡 TIPS CHO CURSOR AI

1. **Generate code tuân thủ patterns hiện có:**
   - Check file `src/app/api/v1/expenses.py` để học pattern
   - Check file `src/app/crud/crud_expense.py` để học CRUD pattern
   
2. **Sử dụng async/await consistently**

3. **Docstrings format:**
```python
def function_name():
    """
    Brief description.
    
    Args:
        param1: Description
        param2: Description
        
    Returns:
        Description of return value
        
    Raises:
        ExceptionType: When this happens
    """
```

4. **Pydantic schemas:**
```python
from pydantic import BaseModel, Field, field_validator
from datetime import date

class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    icon: str = Field(default="📁")
    color: str = Field(default="#000000")
    
    @field_validator('color')
    @classmethod
    def validate_color(cls, v: str) -> str:
        if not v.startswith('#') or len(v) != 7:
            raise ValueError('Color must be hex format #RRGGBB')
        return v
```

---

## 🚀 CHẠY COMMAND NÀY TRÊN CURSOR

1. Mở Cursor AI
2. Select toàn bộ nội dung file này
3. Paste vào Cursor Chat
4. Add prompt: "Implement tất cả các tasks trên theo đúng structure và patterns đã nêu"
5. Review code được generate
6. Test từng endpoint

**Ước tính thời gian:** 2-3 giờ (bao gồm review & test)

---

**Next Step:** Sau khi hoàn thành Backend, chuyển sang `CURSOR_COMMAND_02_FRONTEND_COMPLETION.md`