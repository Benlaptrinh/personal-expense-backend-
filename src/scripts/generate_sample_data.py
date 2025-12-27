"""
Script to generate sample expense data for demo.

Requirements:
- Tạo 50-100 expense records
- Span qua 3-6 tháng
- Cover tất cả categories
- Realistic amounts và descriptions
- Một số recurring expenses

Usage:
    python -m src.scripts.generate_sample_data --count 100 --months 6 --user-id 1
"""

import asyncio
import random
from datetime import date, timedelta
from decimal import Decimal

from faker import Faker
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from ..app.core.config import settings
from ..app.core.db.database import local_session
from ..app.models.category import Category
from ..app.models.expense import Expense

fake = Faker(['vi_VN'])  # Vietnamese locale

# Global session factory (may be overridden if localhost connection needed)
_script_session = local_session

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


def _create_localhost_session():
    """Create a session factory using localhost instead of 'db'."""
    global _script_session
    localhost_uri = f"{settings.POSTGRES_ASYNC_PREFIX}{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@localhost:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    localhost_engine = create_async_engine(localhost_uri, echo=False)
    _script_session = async_sessionmaker(localhost_engine, class_=AsyncSession, expire_on_commit=False)
    return _script_session


async def check_database_connection():
    """Check if database is available before proceeding."""
    from sqlalchemy import text
    
    # Try to connect with current settings first
    print(f"   Connecting to: {settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}")
    
    try:
        async with local_session() as session:
            await session.execute(text("SELECT 1"))
            return True
    except Exception as e:
        error_msg = str(e)
        # If connection failed and server is 'db', try 'localhost' as fallback
        # (This handles case when script runs from host machine)
        if settings.POSTGRES_SERVER == "db" and ("nodename" in error_msg.lower() or "not known" in error_msg.lower()):
            print(f"   ⚠️  Connection to 'db' failed, trying 'localhost'...")
            try:
                # Create session with localhost
                localhost_session_factory = _create_localhost_session()
                async with localhost_session_factory() as session:
                    await session.execute(text("SELECT 1"))
                
                print("   ✅ Successfully connected using 'localhost'")
                print("   💡 Tip: Update src/.env POSTGRES_SERVER=localhost when running from host")
                return True
            except Exception as e2:
                print(f"   ❌ Connection to 'localhost' also failed: {e2}")
        
        print(f"\n❌ Database connection failed: {error_msg}")
        print(f"\n   Connection details:")
        print(f"   - Host: {settings.POSTGRES_SERVER}")
        print(f"   - Port: {settings.POSTGRES_PORT}")
        print(f"   - Database: {settings.POSTGRES_DB}")
        print(f"   - User: {settings.POSTGRES_USER}")
        print("\n💡 Solutions:")
        print("   1. If running from host machine:")
        print("      Update src/.env: POSTGRES_SERVER=localhost")
        print("   2. If running in Docker:")
        print("      Keep POSTGRES_SERVER=db in src/.env")
        print("   3. Ensure database is running:")
        print("      docker compose up -d")
        print("\n   Check database status:")
        print("   docker compose ps")
        return False


async def create_sample_data(count: int = 100, months: int = 6, user_id: int = 1):
    """
    Generate sample expense data.
    
    Args:
        count: Number of expense records to generate
        months: Number of months to span
        user_id: User ID to assign expenses to
    """
    # Check database connection first
    print("Checking database connection...")
    if not await check_database_connection():
        raise ConnectionError("Cannot connect to database. Please start the database first.")
    
    print("✅ Database connection successful!\n")
    
    # Use the session factory (may be localhost if fallback was used)
    async with _script_session() as session:
        # 1. Create categories nếu chưa có
        print("Creating categories...")
        result = await session.execute(select(Category))
        existing_categories = {cat.name: cat for cat in result.scalars().all()}
        
        categories_dict = {}
        for cat_data in CATEGORIES:
            if cat_data["name"] not in existing_categories:
                category = Category(**cat_data)
                session.add(category)
                await session.flush()  # Flush to get the ID
                categories_dict[cat_data["name"]] = category
            else:
                categories_dict[cat_data["name"]] = existing_categories[cat_data["name"]]
        
        await session.commit()
        
        # Refresh to get all categories with IDs
        result = await session.execute(select(Category))
        categories = {cat.name: cat for cat in result.scalars().all()}
        
        # 2. Generate expenses
        print(f"Generating {count} expenses over {months} months...")
        
        expenses = []
        end_date = date.today()
        start_date = end_date - timedelta(days=months * 30)
        
        # Generate recurring expenses first (monthly)
        current_date = start_date
        recurring_count = 0
        while current_date < end_date:
            for cat_name, desc, amount_range in RECURRING_EXPENSES:
                if cat_name in categories:
                    category = categories[cat_name]
                    amount = Decimal(str(random.randint(*amount_range)))
                    
                    expense = Expense(
                        user_id=user_id,
                        category_id=category.id,
                        amount=float(amount),
                        date=current_date,
                        description=desc,
                        is_recurring=True
                    )
                    expenses.append(expense)
                    recurring_count += 1
            
            # Next month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1, day=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1, day=1)
        
        # Generate random expenses
        remaining = max(0, count - len(expenses))
        
        for _ in range(remaining):
            # Random date
            days_diff = (end_date - start_date).days
            expense_date = start_date + timedelta(days=random.randint(0, days_diff))
            
            # Random category
            cat_name = random.choice(list(EXPENSE_TEMPLATES.keys()))
            if cat_name not in categories:
                continue
            category = categories[cat_name]
            
            # Random expense from category templates
            desc_template, amount_range = random.choice(EXPENSE_TEMPLATES[cat_name])
            amount = Decimal(str(random.randint(*amount_range)))
            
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
                amount=float(amount),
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
            if cat_expenses:
                total = sum(e.amount for e in cat_expenses)
                print(f"   {category.icon} {cat_name}: {len(cat_expenses)} expenses, Total: {total:,.0f} VND")


async def main():
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(description='Generate sample expense data')
    parser.add_argument('--count', type=int, default=100, help='Number of expenses to generate')
    parser.add_argument('--months', type=int, default=6, help='Number of months to span')
    parser.add_argument('--user-id', type=int, default=1, help='User ID')
    
    args = parser.parse_args()
    
    try:
        await create_sample_data(args.count, args.months, args.user_id)
    except ConnectionError as e:
        print(f"\n❌ {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

