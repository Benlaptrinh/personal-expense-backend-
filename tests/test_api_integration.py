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
"""

import pytest
from datetime import date
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_complete_expense_workflow(async_client: AsyncClient, test_user, test_category, test_user_token):
    """Test end-to-end expense management."""
    
    headers = {"Authorization": f"Bearer {test_user_token}"}
    
    # 1. Create expense
    expense_data = {
        "category_id": test_category.id,
        "amount": 50000.0,
        "date": date.today().isoformat(),
        "description": "Test expense"
    }
    
    response = await async_client.post("/api/v1/expenses", json=expense_data, headers=headers)
    assert response.status_code == 201
    created = response.json()
    expense_id = created["id"]
    assert created["amount"] == 50000.0
    assert created["description"] == "Test expense"
    
    # 2. List expenses
    response = await async_client.get("/api/v1/expenses", headers=headers)
    assert response.status_code == 200
    expenses = response.json()
    assert len(expenses) > 0
    assert any(exp["id"] == expense_id for exp in expenses)
    
    # 3. Get single expense
    response = await async_client.get(f"/api/v1/expenses/{expense_id}", headers=headers)
    assert response.status_code == 200
    expense = response.json()
    assert expense["id"] == expense_id
    assert expense["amount"] == 50000.0
    
    # 4. Update expense
    update_data = {"amount": 60000.0, "description": "Updated expense"}
    response = await async_client.put(f"/api/v1/expenses/{expense_id}", json=update_data, headers=headers)
    assert response.status_code == 200
    updated = response.json()
    assert updated["amount"] == 60000.0
    assert updated["description"] == "Updated expense"
    
    # 5. Delete expense
    response = await async_client.delete(f"/api/v1/expenses/{expense_id}", headers=headers)
    assert response.status_code == 204
    
    # 6. Verify deleted
    response = await async_client.get(f"/api/v1/expenses/{expense_id}", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_expense_filtering(async_client: AsyncClient, test_user, test_category, test_user_token, db_session):
    """Test filtering expenses by category and date."""
    from src.app.models.expense import Expense
    
    headers = {"Authorization": f"Bearer {test_user_token}"}
    
    # Create multiple expenses with different dates
    from datetime import timedelta
    today = date.today()
    yesterday = today - timedelta(days=1)
    
    expenses = [
        Expense(
            user_id=test_user.id,
            category_id=test_category.id,
            amount=50000.0,
            date=today,
            description="Today expense"
        ),
        Expense(
            user_id=test_user.id,
            category_id=test_category.id,
            amount=30000.0,
            date=yesterday,
            description="Yesterday expense"
        ),
    ]
    db_session.add_all(expenses)
    await db_session.commit()
    
    # Filter by date range
    response = await async_client.get(
        "/api/v1/expenses",
        headers=headers,
        params={"start_date": yesterday.isoformat(), "end_date": today.isoformat()}
    )
    assert response.status_code == 200
    filtered = response.json()
    assert len(filtered) >= 2
    
    # Filter by category
    response = await async_client.get(
        "/api/v1/expenses",
        headers=headers,
        params={"category_id": test_category.id}
    )
    assert response.status_code == 200
    category_filtered = response.json()
    assert all(exp["category_id"] == test_category.id for exp in category_filtered)


@pytest.mark.asyncio
async def test_expense_validation(async_client: AsyncClient, test_user, test_category, test_user_token):
    """Test expense validation (future date, invalid amount)."""
    
    headers = {"Authorization": f"Bearer {test_user_token}"}
    
    # Test future date validation
    from datetime import timedelta
    future_date = date.today() + timedelta(days=1)
    expense_data = {
        "category_id": test_category.id,
        "amount": 50000.0,
        "date": future_date.isoformat(),
        "description": "Future expense"
    }
    
    response = await async_client.post("/api/v1/expenses", json=expense_data, headers=headers)
    assert response.status_code == 422  # Validation error
    
    # Test invalid amount (0)
    expense_data = {
        "category_id": test_category.id,
        "amount": 0.0,
        "date": date.today().isoformat(),
        "description": "Invalid amount"
    }
    
    response = await async_client.post("/api/v1/expenses", json=expense_data, headers=headers)
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_expense_total_summary(async_client: AsyncClient, test_user, test_category, test_user_token, db_session):
    """Test getting total expenses summary."""
    from src.app.models.expense import Expense
    
    headers = {"Authorization": f"Bearer {test_user_token}"}
    
    # Create expenses
    expenses = [
        Expense(
            user_id=test_user.id,
            category_id=test_category.id,
            amount=50000.0,
            date=date.today(),
            description="Expense 1"
        ),
        Expense(
            user_id=test_user.id,
            category_id=test_category.id,
            amount=30000.0,
            date=date.today(),
            description="Expense 2"
        ),
    ]
    db_session.add_all(expenses)
    await db_session.commit()
    
    # Get total
    response = await async_client.get("/api/v1/expenses/summary/total", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert data["total"] >= 80000.0


@pytest.mark.asyncio
async def test_category_crud_workflow(async_client: AsyncClient, test_user_token):
    """Test category CRUD operations."""
    
    headers = {"Authorization": f"Bearer {test_user_token}"}
    
    # 1. Create category
    category_data = {
        "name": "Test Category",
        "icon": "🍔",
        "color": "#FF6B6B"
    }
    
    response = await async_client.post("/api/v1/expenses/categories", json=category_data, headers=headers)
    assert response.status_code == 201
    created = response.json()
    category_id = created["id"]
    assert created["name"] == "Test Category"
    
    # 2. List categories
    response = await async_client.get("/api/v1/expenses/categories", headers=headers)
    assert response.status_code == 200
    categories = response.json()
    assert len(categories) > 0
    assert any(cat["id"] == category_id for cat in categories)
    
    # 3. Update category
    update_data = {"name": "Updated Category", "color": "#00FF00"}
    response = await async_client.put(f"/api/v1/expenses/categories/{category_id}", json=update_data, headers=headers)
    assert response.status_code == 200
    updated = response.json()
    assert updated["name"] == "Updated Category"
    assert updated["color"] == "#00FF00"
    
    # 4. Delete category
    response = await async_client.delete(f"/api/v1/expenses/categories/{category_id}", headers=headers)
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_expense_unauthorized_access(async_client: AsyncClient):
    """Test that unauthorized requests are rejected."""
    
    # Try to access expenses without token
    response = await async_client.get("/api/v1/expenses")
    assert response.status_code == 401  # Unauthorized
    
    # Try with invalid token
    headers = {"Authorization": "Bearer invalid_token"}
    response = await async_client.get("/api/v1/expenses", headers=headers)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_expense_user_isolation(async_client: AsyncClient, db_session, test_category):
    """Test that users can only see their own expenses."""
    from src.app.models.user import User
    from src.app.models.expense import Expense
    from src.app.core.security import get_password_hash, create_access_token
    
    # Create two users
    user1 = User(
        name="User 1",
        username="user1",
        email="user1@test.com",
        hashed_password=get_password_hash("password123")
    )
    user2 = User(
        name="User 2",
        username="user2",
        email="user2@test.com",
        hashed_password=get_password_hash("password123")
    )
    db_session.add_all([user1, user2])
    await db_session.commit()
    await db_session.refresh(user1)
    await db_session.refresh(user2)
    
    # Create expenses for both users
    expense1 = Expense(
        user_id=user1.id,
        category_id=test_category.id,
        amount=50000.0,
        date=date.today(),
        description="User 1 expense"
    )
    expense2 = Expense(
        user_id=user2.id,
        category_id=test_category.id,
        amount=30000.0,
        date=date.today(),
        description="User 2 expense"
    )
    db_session.add_all([expense1, expense2])
    await db_session.commit()
    
    # Create token for user1
    token_data = {
        "sub": user1.username,
        "id": user1.id,
        "email": user1.email,
    }
    token1 = await create_access_token(token_data)
    headers1 = {"Authorization": f"Bearer {token1}"}
    
    # User1 should only see their own expenses
    response = await async_client.get("/api/v1/expenses", headers=headers1)
    assert response.status_code == 200
    expenses = response.json()
    assert all(exp["user_id"] == user1.id for exp in expenses)
    assert all(exp["description"] == "User 1 expense" for exp in expenses)

