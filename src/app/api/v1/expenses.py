from collections.abc import Sequence
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies import get_current_user
from ...core.db.database import async_get_db
from ...crud.crud_expense import crud_budgets, crud_categories, crud_expenses
from ...schemas.budget import BudgetCreate, BudgetRead, BudgetUpdate
from ...schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from ...schemas.expense import ExpenseCreate, ExpenseRead, ExpenseUpdate

router = APIRouter(prefix="/expenses", tags=["expenses"])


UserDep = Annotated[dict, Depends(get_current_user)]
DbDep = Annotated[AsyncSession, Depends(async_get_db)]


@router.get("/categories", response_model=Sequence[CategoryRead])
async def list_categories(db: DbDep) -> Sequence[CategoryRead]:
    categories = await crud_categories.list(db)
    return [CategoryRead.model_validate(c) for c in categories]


@router.post("/categories", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(category_in: CategoryCreate, db: DbDep) -> CategoryRead:
    try:
        category = await crud_categories.create(db, category_in)
        return CategoryRead.model_validate(category)
    except ValueError as e:
        # Handle duplicate name or validation errors from CRUD
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        ) from e
    except Exception as e:
        # Handle other unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create category: {str(e)}"
        ) from e


@router.put("/categories/{category_id}", response_model=CategoryRead)
async def update_category(category_id: int, category_in: CategoryUpdate, db: DbDep) -> CategoryRead:
    category = await crud_categories.get(db, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    try:
        category = await crud_categories.update(db, category, category_in)
        return CategoryRead.model_validate(category)
    except ValueError as e:
        # Handle duplicate name or validation errors from CRUD
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        ) from e
    except Exception as e:
        # Handle other unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update category: {str(e)}"
        ) from e


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(category_id: int, db: DbDep) -> None:
    category = await crud_categories.get(db, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    try:
        await crud_categories.delete(db, category)
    except Exception as e:
        # Handle unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete category: {str(e)}"
        ) from e


@router.post("", response_model=ExpenseRead, status_code=status.HTTP_201_CREATED)
async def create_expense(expense_in: ExpenseCreate, db: DbDep, current_user: UserDep) -> ExpenseRead:
    expense = await crud_expenses.create(db, current_user["id"], expense_in)
    return ExpenseRead.model_validate(expense)


@router.get("", response_model=Sequence[ExpenseRead])
async def list_expenses(
    db: DbDep,
    current_user: UserDep,
    category_id: int | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> Sequence[ExpenseRead]:
    expenses = await crud_expenses.list(
        db,
        user_id=current_user["id"],
        category_id=category_id,
        start_date=start_date,
        end_date=end_date,
    )
    return [ExpenseRead.model_validate(e) for e in expenses]


# IMPORTANT: Specific routes must be defined BEFORE path parameter routes
# to avoid routing conflicts (e.g., /budgets vs /{expense_id})

@router.get("/summary/total")
async def get_total_expenses(
    db: DbDep,
    current_user: UserDep,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> dict:
    total = await crud_expenses.get_total(
        db,
        user_id=current_user["id"],
        start_date=start_date,
        end_date=end_date,
    )
    return {"total": total}


@router.post("/budgets", response_model=BudgetRead, status_code=status.HTTP_201_CREATED)
async def create_budget(
    budget_in: BudgetCreate,
    db: DbDep,
    current_user: UserDep,
) -> BudgetRead:
    budget = await crud_budgets.create(db, current_user["id"], budget_in)
    return BudgetRead.model_validate(budget)


@router.get("/budgets", response_model=Sequence[BudgetRead])
async def list_budgets(db: DbDep, current_user: UserDep) -> Sequence[BudgetRead]:
    budgets = await crud_budgets.list(db, current_user["id"])
    # Convert SQLAlchemy models to Pydantic models
    # FastAPI will use response_model to serialize, but we need to convert first
    result = []
    for budget in budgets:
        result.append(BudgetRead(
            id=budget.id,
            user_id=budget.user_id,
            amount=float(budget.amount),
            period_type=budget.period_type,
            start_date=budget.start_date,
            end_date=budget.end_date,
            category_id=budget.category_id,
        ))
    return result


@router.put("/budgets/{budget_id}", response_model=BudgetRead)
async def update_budget(
    budget_id: int,
    budget_in: BudgetUpdate,
    db: DbDep,
    current_user: UserDep,
) -> BudgetRead:
    budget = await crud_budgets.get(db, budget_id, current_user["id"])
    if not budget:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found")
    budget = await crud_budgets.update(db, budget, budget_in)
    return BudgetRead.model_validate(budget)


@router.delete("/budgets/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget(budget_id: int, db: DbDep, current_user: UserDep) -> None:
    budget = await crud_budgets.get(db, budget_id, current_user["id"])
    if not budget:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found")
    await crud_budgets.delete(db, budget)


# Path parameter routes must be defined AFTER specific routes
@router.get("/{expense_id}", response_model=ExpenseRead)
async def get_expense(expense_id: int, db: DbDep, current_user: UserDep) -> ExpenseRead:
    expense = await crud_expenses.get(db, expense_id, current_user["id"])
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    return ExpenseRead.model_validate(expense)


@router.put("/{expense_id}", response_model=ExpenseRead)
async def update_expense(
    expense_id: int,
    expense_in: ExpenseUpdate,
    db: DbDep,
    current_user: UserDep,
) -> ExpenseRead:
    expense = await crud_expenses.get(db, expense_id, current_user["id"])
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    expense = await crud_expenses.update(db, expense, expense_in)
    return ExpenseRead.model_validate(expense)


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(expense_id: int, db: DbDep, current_user: UserDep) -> None:
    expense = await crud_expenses.get(db, expense_id, current_user["id"])
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    await crud_expenses.delete(db, expense)


