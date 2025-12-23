"""
Automated test script for backend completion.
Tests all new endpoints: Categories, Statistics, Files.
"""
import csv
import io
from datetime import date, datetime, timedelta
from typing import Any

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.crud.crud_category import crud_category
from src.app.crud.crud_expense import crud_expenses
from src.app.models.category import Category
from src.app.models.expense import Expense
from src.app.schemas.category import CategoryCreate
from src.app.schemas.expense import ExpenseCreate
from tests.conftest import get_test_client
from tests.helpers.generators import create_user


@pytest.mark.asyncio
async def test_category_crud(db: AsyncSession):
    """Test Category CRUD operations."""
    # Create category
    category_data = CategoryCreate(name="Test Category", icon="📁", color="#FF0000")
    category = await crud_category.create(db, category_data)
    assert category.id is not None
    assert category.name == "Test Category"

    # Get category
    retrieved = await crud_category.get(db, category.id)
    assert retrieved is not None
    assert retrieved.name == "Test Category"

    # List categories
    categories = await crud_category.list(db)
    assert len(categories) > 0
    assert any(c.id == category.id for c in categories)

    # Get by name
    by_name = await crud_category.get_by_name(db, "Test Category")
    assert by_name is not None
    assert by_name.id == category.id

    # Get with expense count
    with_count = await crud_category.get_with_expense_count(db)
    assert len(with_count) > 0

    # Update category
    from src.app.schemas.category import CategoryUpdate

    update_data = CategoryUpdate(name="Updated Category", color="#00FF00")
    updated = await crud_category.update(db, category, update_data)
    assert updated.name == "Updated Category"
    assert updated.color == "#00FF00"

    # Delete category (should succeed if no expenses)
    await crud_category.delete(db, updated)
    deleted = await crud_category.get(db, category.id)
    assert deleted is None


@pytest.mark.asyncio
async def test_category_delete_with_expenses(db: AsyncSession, test_user: dict):
    """Test that category deletion fails when it has expenses."""
    # Create category
    category = await crud_category.create(
        db, CategoryCreate(name="Category with Expenses", icon="💰", color="#0000FF")
    )

    # Create expense for this category
    expense = await crud_expenses.create(
        db,
        test_user["id"],
        ExpenseCreate(
            amount=100.0,
            category_id=category.id,
            date=date.today(),
            description="Test expense",
        ),
    )
    assert expense.id is not None

    # Try to delete category - should raise exception
    from src.app.exceptions.expense_exceptions import CategoryHasExpensesException

    with pytest.raises(CategoryHasExpensesException):
        await crud_category.delete(db, category)


@pytest.mark.asyncio
async def test_statistics_service(db: AsyncSession, test_user: dict):
    """Test statistics service functions."""
    from src.app.services import statistics_expense as stats_service

    # Create test expenses
    category = await crud_category.create(
        db, CategoryCreate(name="Test Stats Category", icon="📊", color="#FF00FF")
    )

    today = date.today()
    expenses_data = [
        ExpenseCreate(
            amount=100.0,
            category_id=category.id,
            date=today - timedelta(days=i),
            description=f"Expense {i}",
        )
        for i in range(5)
    ]

    for exp_data in expenses_data:
        await crud_expenses.create(db, test_user["id"], exp_data)

    # Test total expenses
    total = await stats_service.total_expenses(db, test_user["id"])
    assert total >= 500.0  # At least 5 * 100

    # Test expenses by category
    by_category = await stats_service.expenses_by_category(
        db, test_user["id"], start_date=today - timedelta(days=10), end_date=today
    )
    assert len(by_category) > 0
    assert "category_name" in by_category[0]
    assert "total" in by_category[0]
    assert "count" in by_category[0]
    assert "percentage" in by_category[0]

    # Test daily trend
    trend = await stats_service.daily_trend(
        db, test_user["id"], start_date=today - timedelta(days=10), end_date=today
    )
    assert len(trend) > 0
    assert "date" in trend[0]
    assert "total" in trend[0]

    # Test monthly summary (list)
    monthly_list = await stats_service.monthly_summary(db, test_user["id"])
    assert isinstance(monthly_list, list)

    # Test monthly summary (detailed)
    monthly_detail = await stats_service.monthly_summary(
        db, test_user["id"], year=today.year, month=today.month
    )
    assert isinstance(monthly_detail, dict)
    assert "total" in monthly_detail
    assert "by_category" in monthly_detail
    assert "top_5_expenses" in monthly_detail
    assert "daily_totals" in monthly_detail

    # Test expense comparison
    comparison = await stats_service.get_expense_comparison(
        db, test_user["id"], today.year, today.month
    )
    assert "current_total" in comparison
    assert "previous_total" in comparison
    assert "change_percentage" in comparison
    assert "change_amount" in comparison


@pytest.mark.asyncio
async def test_file_operations(db: AsyncSession, test_user: dict):
    """Test file import/export operations."""
    from src.app.services.file_operations_expense import (
        export_expenses_to_csv,
        import_expenses_from_csv,
    )

    # Create test expenses
    category = await crud_category.create(
        db, CategoryCreate(name="File Test Category", icon="📄", color="#00FFFF")
    )

    expenses_data = [
        ExpenseCreate(
            amount=50.0 + i * 10,
            category_id=category.id,
            date=date.today() - timedelta(days=i),
            description=f"Test expense {i}",
            is_recurring=(i % 2 == 0),
        )
        for i in range(3)
    ]

    created_expenses = []
    for exp_data in expenses_data:
        expense = await crud_expenses.create(db, test_user["id"], exp_data)
        created_expenses.append(expense)

    # Test CSV export
    csv_bytes = await export_expenses_to_csv(db, test_user["id"], created_expenses)
    assert len(csv_bytes) > 0

    # Verify CSV content
    csv_text = csv_bytes.decode("utf-8")
    reader = csv.DictReader(io.StringIO(csv_text))
    rows = list(reader)
    assert len(rows) == 3
    assert "amount" in rows[0]
    assert "category_id" in rows[0]
    assert "date" in rows[0]

    # Test CSV import
    # Create a new CSV content
    buffer = io.StringIO()
    writer = csv.DictWriter(
        buffer, fieldnames=["amount", "category_id", "date", "description", "is_recurring"]
    )
    writer.writeheader()
    writer.writerow(
        {
            "amount": "200.0",
            "category_id": str(category.id),
            "date": date.today().isoformat(),
            "description": "Imported expense",
            "is_recurring": "false",
        }
    )
    csv_content = buffer.getvalue().encode("utf-8")

    # Import
    imported_count = await import_expenses_from_csv(db, test_user["id"], csv_content)
    assert imported_count == 1

    # Verify imported expense exists
    all_expenses = await crud_expenses.list(db, test_user["id"])
    assert len(all_expenses) >= 4  # 3 original + 1 imported


@pytest.mark.asyncio
async def test_excel_export(db: AsyncSession, test_user: dict):
    """Test Excel export functionality."""
    try:
        from src.app.services.file_operations_expense import export_expenses_to_excel
    except ImportError:
        pytest.skip("openpyxl not installed")

    # Create test expenses
    category = await crud_category.create(
        db, CategoryCreate(name="Excel Test Category", icon="📊", color="#FFFF00")
    )

    expenses_data = [
        ExpenseCreate(
            amount=75.0,
            category_id=category.id,
            date=date.today() - timedelta(days=i),
            description=f"Excel test {i}",
        )
        for i in range(2)
    ]

    created_expenses = []
    for exp_data in expenses_data:
        expense = await crud_expenses.create(db, test_user["id"], exp_data)
        created_expenses.append(expense)

    # Test Excel export
    excel_bytes = await export_expenses_to_excel(
        db, test_user["id"], created_expenses, None, None
    )
    assert len(excel_bytes) > 0

    # Verify it's a valid Excel file (starts with PK header for ZIP format)
    assert excel_bytes[:2] == b"PK"  # Excel files are ZIP archives


@pytest.mark.asyncio
async def test_api_endpoints_integration(test_client: httpx.AsyncClient, test_user_token: str):
    """Test API endpoints integration."""
    headers = {"Authorization": f"Bearer {test_user_token}"}

    # Test GET /api/v1/categories
    response = await test_client.get("/api/v1/categories", headers=headers)
    assert response.status_code == 200
    categories = response.json()
    assert isinstance(categories, list)

    # Test POST /api/v1/categories
    category_data = {"name": "API Test Category", "icon": "🧪", "color": "#123456"}
    response = await test_client.post("/api/v1/categories", json=category_data, headers=headers)
    assert response.status_code == 201
    created_category = response.json()
    assert created_category["name"] == "API Test Category"
    category_id = created_category["id"]

    # Test GET /api/v1/categories/{id}
    response = await test_client.get(f"/api/v1/categories/{category_id}", headers=headers)
    assert response.status_code == 200
    retrieved = response.json()
    assert retrieved["id"] == category_id

    # Test PUT /api/v1/categories/{id}
    update_data = {"name": "Updated API Category", "color": "#654321"}
    response = await test_client.put(
        f"/api/v1/categories/{category_id}", json=update_data, headers=headers
    )
    assert response.status_code == 200
    updated = response.json()
    assert updated["name"] == "Updated API Category"

    # Test statistics endpoints
    # GET /api/v1/statistics/by-category
    response = await test_client.get(
        "/api/v1/statistics/by-category", headers=headers, params={"start_date": "2024-01-01"}
    )
    assert response.status_code == 200
    by_category = response.json()
    assert isinstance(by_category, list)

    # GET /api/v1/statistics/trend
    response = await test_client.get(
        "/api/v1/statistics/trend", headers=headers, params={"start_date": "2024-01-01"}
    )
    assert response.status_code == 200
    trend = response.json()
    assert isinstance(trend, list)

    # GET /api/v1/statistics/monthly-report
    response = await test_client.get("/api/v1/statistics/monthly-report", headers=headers)
    assert response.status_code == 200
    monthly = response.json()
    assert isinstance(monthly, list)

    # GET /api/v1/statistics/comparison
    today = date.today()
    response = await test_client.get(
        "/api/v1/statistics/comparison",
        headers=headers,
        params={"year": today.year, "month": today.month},
    )
    assert response.status_code == 200
    comparison = response.json()
    assert "current_total" in comparison
    assert "previous_total" in comparison

    # Test file endpoints
    # GET /api/v1/files/export/csv
    response = await test_client.get("/api/v1/files/export/csv", headers=headers)
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"

    # Test DELETE /api/v1/categories/{id} (should fail if has expenses)
    # First create an expense
    expense_data = {
        "amount": 100.0,
        "category_id": category_id,
        "date": date.today().isoformat(),
        "description": "Test expense for category deletion",
    }
    response = await test_client.post("/api/v1/expenses", json=expense_data, headers=headers)
    assert response.status_code == 201

    # Try to delete category - should fail
    response = await test_client.delete(f"/api/v1/categories/{category_id}", headers=headers)
    assert response.status_code == 400  # Bad request - category has expenses
    assert "expenses" in response.json()["detail"].lower()
