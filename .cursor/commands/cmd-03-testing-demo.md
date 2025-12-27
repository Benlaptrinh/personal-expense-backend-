# CURSOR AI COMMAND #3: TESTING & DEMO PREPARATION

## 🎯 MỤC TIÊU
Hoàn thiện testing và chuẩn bị demo:
- Generate sample data (50-100 expense records)
- Basic unit tests cho critical functions
- Integration test cho main workflows
- Demo video script & checklist

---

## 📋 CONTEXT DỰ ÁN

**Đã hoàn thành:**
- ✅ Backend APIs (Command #1)
- ✅ Frontend UI (Command #2)

**Cần làm tiếp:**
- ❌ Sample data generation (T026)
- ❌ Unit tests (T023-T024)
- ❌ Integration tests (T025)
- ❌ Demo preparation (T027)

---

## 🔨 TASKS CẦN LÀM

### TASK 1: Sample Data Generation (T026)

**File cần tạo: `scripts/generate_sample_data.py`**

```python
"""
Script to generate sample expense data for demo.

Requirements:
- Tạo 50-100 expense records
- Span qua 3-6 tháng
- Cover tất cả categories
- Realistic amounts và descriptions
- Một số recurring expenses

Usage:
    python scripts/generate_sample_data.py --count 100 --months 6

Implementation:
```python
import asyncio
import random
from datetime import date, timedelta
from decimal import Decimal
from faker import Faker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Import models
import sys
sys.path.insert(0, 'src')
from app.models.expense import Category, Expense
from app.core.config import settings

fake = Faker(['vi_VN'])  # Vietnamese locale

# Category data với icons và colors
CATEGORIES = [
    {"name": "Ăn uống", "icon": "🍔", "color": "#FF6B6B"},
    {"name": "Di chuyển", "icon": "🚗", "color": "#4ECDC4"},
    {"name": "Giải trí", "icon": "🎮", "color": "#95E1D3"},
    {"name": "Học tập", "icon": "📚", "color": "#45B7D1"},
    {"name": "Mua sắm", "icon": "🛍️", "color": "#FFA07A"},
    {"name": "Y tế", "icon": "🏥", "color": "#98D8C8"},
    {"name": "Hóa đơn", "icon": "💡", "color": "#FDCB6E"},
    {"name": "Khác", "icon": "📦", "color": "#6C5CE7"}
]

# Expense templates cho từng category
EXPENSE_TEMPLATES = {
    "Ăn uống": [
        ("Ăn sáng", (15000, 50000)),
        ("Ăn trưa", (30000, 80000)),
        ("Ăn tối", (40000, 150000)),
        ("Coffee", (25000, 60000)),
        ("Trà sữa", (30000, 50000)),
        ("Ăn vặt", (20000, 40000)),
    ],
    "Di chuyển": [
        ("Grab/Taxi", (30000, 150000)),
        ("Xe bus", (7000, 7000)),
        ("Xăng xe", (100000, 300000)),
        ("Grab Food ship", (10000, 30000)),
    ],
    "Giải trí": [
        ("Xem phim", (80000, 150000)),
        ("Karaoke", (100000, 300000)),
        ("Game", (50000, 200000)),
        ("Du lịch cuối tuần", (500000, 2000000)),
    ],
    "Học tập": [
        ("Sách", (50000, 300000)),
        ("Khóa học online", (200000, 1000000)),
        ("Văn phòng phẩm", (30000, 100000)),
    ],
    "Mua sắm": [
        ("Quần áo", (100000, 500000)),
        ("Giày dép", (150000, 800000)),
        ("Mỹ phẩm", (50000, 300000)),
        ("Điện tử", (300000, 5000000)),
    ],
    "Y tế": [
        ("Thuốc", (50000, 300000)),
        ("Khám bệnh", (100000, 500000)),
        ("Vitamin", (100000, 300000)),
    ],
    "Hóa đơn": [
        ("Điện", (200000, 500000)),
        ("Nước", (50000, 150000)),
        ("Internet", (150000, 300000)),
        ("Điện thoại", (100000, 200000)),
    ],
    "Khác": [
        ("Quà tặng", (100000, 500000)),
        ("Từ thiện", (50000, 300000)),
        ("Sửa chữa", (100000, 500000)),
    ]
}

# Recurring expenses (monthly)
RECURRING_EXPENSES = [
    ("Hóa đơn", "Tiền điện tháng", (200000, 400000)),
    ("Hóa đơn", "Tiền nước tháng", (50000, 100000)),
    ("Hóa đơn", "Internet", (150000, 200000)),
    ("Học tập", "Khóa học online", (300000, 500000)),
]

async def create_sample_data(count: int = 100, months: int = 6, user_id: int = 1):
    """
    Generate sample expense data.
    
    Args:
        count: Number of expense records to generate
        months: Number of months to span
        user_id: User ID to assign expenses to
    """
    # Create async engine
    engine = create_async_engine(settings.ASYNC_POSTGRES_URI)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # 1. Create categories nếu chưa có
        print("Creating categories...")
        for cat_data in CATEGORIES:
            category = Category(**cat_data)
            session.add(category)
        
        await session.commit()
        
        # Get categories from DB
        from sqlalchemy import select
        result = await session.execute(select(Category))
        categories = {cat.name: cat for cat in result.scalars().all()}
        
        # 2. Generate expenses
        print(f"Generating {count} expenses over {months} months...")
        
        expenses = []
        end_date = date.today()
        start_date = end_date - timedelta(days=months * 30)
        
        # Generate recurring expenses first (monthly)
        current_date = start_date
        while current_date < end_date:
            for cat_name, desc, amount_range in RECURRING_EXPENSES:
                category = categories[cat_name]
                amount = Decimal(random.randint(*amount_range))
                
                expense = Expense(
                    user_id=user_id,
                    category_id=category.id,
                    amount=amount,
                    date=current_date,
                    description=desc,
                    is_recurring=True
                )
                expenses.append(expense)
            
            # Next month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1)
        
        # Generate random expenses
        remaining = count - len(expenses)
        
        for _ in range(remaining):
            # Random date
            days_diff = (end_date - start_date).days
            expense_date = start_date + timedelta(days=random.randint(0, days_diff))
            
            # Random category
            cat_name = random.choice(list(EXPENSE_TEMPLATES.keys()))
            category = categories[cat_name]
            
            # Random expense from category templates
            desc_template, amount_range = random.choice(EXPENSE_TEMPLATES[cat_name])
            amount = Decimal(random.randint(*amount_range))
            
            # Add some variation to description
            descriptions = [
                desc_template,
                f"{desc_template} - {fake.company()}",
                f"{desc_template} ({fake.city()})",
                desc_template
            ]
            description = random.choice(descriptions)
            
            expense = Expense(
                user_id=user_id,
                category_id=category.id,
                amount=amount,
                date=expense_date,
                description=description,
                is_recurring=False
            )
            expenses.append(expense)
        
        # Bulk insert
        session.add_all(expenses)
        await session.commit()
        
        print(f"✅ Created {len(expenses)} expenses!")
        print(f"   - Recurring: {sum(1 for e in expenses if e.is_recurring)}")
        print(f"   - One-time: {sum(1 for e in expenses if not e.is_recurring)}")
        
        # Print summary by category
        print("\nSummary by category:")
        for cat_name, category in categories.items():
            cat_expenses = [e for e in expenses if e.category_id == category.id]
            total = sum(e.amount for e in cat_expenses)
            print(f"   {category.icon} {cat_name}: {len(cat_expenses)} expenses, Total: {total:,.0f} VND")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate sample expense data')
    parser.add_argument('--count', type=int, default=100, help='Number of expenses to generate')
    parser.add_argument('--months', type=int, default=6, help='Number of months to span')
    parser.add_argument('--user-id', type=int, default=1, help='User ID')
    
    args = parser.parse_args()
    
    asyncio.run(create_sample_data(args.count, args.months, args.user_id))
```
"""
```

**Dependencies cần thêm:**
```toml
# Thêm vào pyproject.toml
[project]
dependencies = [
    # ... existing
    "faker>=20.0.0",  # For generating fake data
]
```

**Chạy script:**
```bash
# Sau khi backend đã chạy và có user_id=1
uv run python scripts/generate_sample_data.py --count 100 --months 6
```

---

### TASK 2: Unit Tests - Backend (T023)

**File cần tạo: `tests/test_crud_expense.py`**

```python
"""
Unit tests cho Expense CRUD operations.

Tests cần có:
- test_create_expense: Create expense successfully
- test_create_expense_invalid_amount: Fail with amount <= 0
- test_create_expense_invalid_date: Fail with future date
- test_get_expense: Get existing expense
- test_get_expense_not_found: Return None for non-existent
- test_list_expenses_with_filters: Filter by category and date
- test_update_expense: Update expense successfully
- test_delete_expense: Delete expense successfully

Sample:
```python
import pytest
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import crud_expense
from app.schemas.expense import ExpenseCreate, ExpenseUpdate
from app.models.expense import Expense, Category

@pytest.mark.asyncio
async def test_create_expense(db_session: AsyncSession, test_user, test_category):
    '''Test creating a new expense'''
    expense_data = ExpenseCreate(
        category_id=test_category.id,
        amount=Decimal("50000"),
        date=date.today(),
        description="Test expense"
    )
    
    expense = await crud_expense.create(db_session, expense_data, test_user.id)
    
    assert expense.id is not None
    assert expense.amount == Decimal("50000")
    assert expense.category_id == test_category.id
    assert expense.user_id == test_user.id

@pytest.mark.asyncio
async def test_create_expense_future_date(db_session: AsyncSession, test_user, test_category):
    '''Test that creating expense with future date fails validation'''
    future_date = date.today() + timedelta(days=1)
    
    expense_data = ExpenseCreate(
        category_id=test_category.id,
        amount=Decimal("50000"),
        date=future_date,
        description="Test expense"
    )
    
    # Should raise ValidationError from Pydantic
    with pytest.raises(ValueError):
        await crud_expense.create(db_session, expense_data, test_user.id)

@pytest.mark.asyncio
async def test_list_expenses_with_category_filter(db_session: AsyncSession, test_user):
    '''Test filtering expenses by category'''
    # Create 2 categories and expenses
    cat1 = Category(name="Food", icon="🍔", color="#FF0000")
    cat2 = Category(name="Transport", icon="🚗", color="#00FF00")
    db_session.add_all([cat1, cat2])
    await db_session.commit()
    
    expense1 = Expense(
        user_id=test_user.id,
        category_id=cat1.id,
        amount=Decimal("50000"),
        date=date.today(),
        description="Lunch"
    )
    expense2 = Expense(
        user_id=test_user.id,
        category_id=cat2.id,
        amount=Decimal("30000"),
        date=date.today(),
        description="Taxi"
    )
    db_session.add_all([expense1, expense2])
    await db_session.commit()
    
    # Filter by cat1
    filtered = await crud_expense.list(db_session, test_user.id, category_id=cat1.id)
    
    assert len(filtered) == 1
    assert filtered[0].category_id == cat1.id

# ... more tests
```
"""
```

**File cần tạo: `tests/conftest.py`**

```python
"""
Pytest fixtures cho testing.

Fixtures:
- db_session: Async database session
- test_user: Test user
- test_category: Test category
- test_expense: Test expense
"""
```

---

### TASK 3: Integration Tests (T025)

**File cần tạo: `tests/test_api_integration.py`**

```python
"""
Integration tests cho main workflows.

Test scenarios:
1. Complete expense workflow:
   - Login
   - Create expense
   - List expenses
   - Update expense
   - Delete expense

2. Statistics workflow:
   - Create multiple expenses
   - Get stats by category
   - Get monthly report

3. Import/Export workflow:
   - Export to CSV
   - Import from CSV
   - Verify data

Sample:
```python
import pytest
from httpx import AsyncClient
from datetime import date

@pytest.mark.asyncio
async def test_complete_expense_workflow(client: AsyncClient, test_user_token):
    '''Test end-to-end expense management'''
    
    headers = {"Authorization": f"Bearer {test_user_token}"}
    
    # 1. Create expense
    expense_data = {
        "category_id": 1,
        "amount": 50000,
        "date": date.today().isoformat(),
        "description": "Test expense"
    }
    
    response = await client.post("/api/v1/expenses", json=expense_data, headers=headers)
    assert response.status_code == 201
    created = response.json()
    expense_id = created["id"]
    
    # 2. List expenses
    response = await client.get("/api/v1/expenses", headers=headers)
    assert response.status_code == 200
    expenses = response.json()
    assert len(expenses) > 0
    
    # 3. Update expense
    update_data = {"amount": 60000}
    response = await client.put(f"/api/v1/expenses/{expense_id}", json=update_data, headers=headers)
    assert response.status_code == 200
    updated = response.json()
    assert updated["amount"] == 60000
    
    # 4. Delete expense
    response = await client.delete(f"/api/v1/expenses/{expense_id}", headers=headers)
    assert response.status_code == 204
    
    # 5. Verify deleted
    response = await client.get(f"/api/v1/expenses/{expense_id}", headers=headers)
    assert response.status_code == 404
```
"""
```

---

### TASK 4: Demo Preparation (T027)

**File cần tạo: `docs/DEMO_SCRIPT.md`**

```markdown
# Demo Video Script (5-7 phút)

## 📋 Checklist trước khi record

- [ ] Backend running (`docker compose up`)
- [ ] Frontend running (`./run_frontend.sh`)
- [ ] Sample data đã generate (100 expenses)
- [ ] Test user đã login
- [ ] Trình duyệt fullscreen
- [ ] Mic test
- [ ] Screen recording software ready

## 🎬 Script (7 phút)

### 1. Intro (30 giây)
**Screen:** Homepage
**Script:**
> "Xin chào! Hôm nay tôi sẽ demo ứng dụng Personal Expense Manager - 
> một ứng dụng quản lý chi tiêu cá nhân được xây dựng bằng FastAPI và Streamlit.
> Ứng dụng giúp theo dõi chi tiêu, phân tích thống kê và quản lý ngân sách."

### 2. Dashboard Overview (1 phút)
**Screen:** Homepage
**Actions:**
- Chỉ vào quick stats cards
- Scroll xuống charts
- Highlight recent expenses

**Script:**
> "Trên trang chủ, chúng ta có overview về chi tiêu.
> Tổng chi tiêu all-time là X triệu đồng, tháng này là Y.
> Biểu đồ tròn cho thấy phân bổ chi tiêu theo danh mục,
> và line chart hiển thị xu hướng 7 ngày qua."

### 3. Add Expense (1.5 phút)
**Screen:** Add Expense page
**Actions:**
- Fill form: Amount=50000, Category=Ăn uống, Date=today, Description="Ăn trưa"
- Submit form
- Show success message

**Script:**
> "Để thêm khoản chi mới, vào trang Add Expense.
> Nhập số tiền, chọn danh mục, ngày, và mô tả.
> Form có validation - số tiền phải > 0, ngày không được ở tương lai.
> Submit và khoản chi được lưu thành công."

### 4. View & Edit Expenses (1.5 phút)
**Screen:** View Expenses page
**Actions:**
- Show filter by date range
- Filter by category
- Select expense to edit
- Update amount
- Show updated expense

**Script:**
> "Trang View Expenses hiển thị tất cả chi tiêu với filters.
> Có thể lọc theo khoảng thời gian, theo danh mục.
> Click Edit để sửa, Update thành công.
> Click Delete để xóa với confirmation dialog."

### 5. Statistics Dashboard (1.5 phút)
**Screen:** Statistics page
**Actions:**
- Show pie chart
- Show bar chart
- Show monthly report
- Highlight insights

**Script:**
> "Statistics Dashboard cung cấp nhiều biểu đồ phân tích.
> Pie chart cho thấy category nào chi nhiều nhất.
> Bar chart so sánh các tháng.
> Monthly report tổng hợp chi tiết."

### 6. Import/Export (1 phút)
**Screen:** Import/Export page
**Actions:**
- Click Export CSV
- Open CSV file
- Upload CSV
- Show import success

**Script:**
> "Ứng dụng hỗ trợ import/export CSV và Excel.
> Export để backup hoặc phân tích trong Excel.
> Import để nhanh chóng thêm nhiều chi tiêu."

### 7. Exception Handling Demo (30 giây)
**Screen:** Add Expense
**Actions:**
- Try to add expense với amount = 0 → Show error
- Try future date → Show error

**Script:**
> "Ứng dụng có đầy đủ exception handling.
> Nhập số tiền 0 - báo lỗi.
> Chọn ngày tương lai - báo lỗi validation."

### 8. Outro (30 giây)
**Screen:** Homepage
**Script:**
> "Tóm lại, ứng dụng có đầy đủ CRUD operations,
> statistics, visualization, import/export.
> Cảm ơn đã xem demo!"

## 🎥 Recording Tips

1. **Chuẩn bị:**
   - Close unnecessary tabs/apps
   - Hide personal info
   - Prepare sample data
   - Script sẵn Vietnamese text

2. **Recording:**
   - Use OBS hoặc Loom
   - 1080p resolution
   - 30fps minimum
   - Record audio separately if needed

3. **Post-production:**
   - Cut mistakes
   - Add text overlays for key points
   - Add background music (optional)
   - Export as MP4

## 🚨 Backup Plan

Nếu live demo fail:
- [ ] Có pre-recorded video backup
- [ ] Screenshots của tất cả features
- [ ] Sample data CSV để show