from datetime import date
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies import get_current_user
from ...core.db.database import async_get_db
from ...services import statistics_expense as stats_service

router = APIRouter(prefix="/statistics", tags=["statistics"])


UserDep = Annotated[dict, Depends(get_current_user)]
DbDep = Annotated[AsyncSession, Depends(async_get_db)]


@router.get("/total")
async def api_total_expenses(
    db: DbDep,
    current_user: UserDep,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> dict[str, float]:
    total = await stats_service.total_expenses(db, current_user["id"], start_date, end_date)
    return {"total": total}


@router.get("/by-category")
async def api_by_category(
    db: DbDep,
    current_user: UserDep,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> list[dict[str, Any]]:
    return await stats_service.expenses_by_category(db, current_user["id"], start_date, end_date)


@router.get("/trend")
async def api_trend(
    db: DbDep,
    current_user: UserDep,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> list[dict[str, Any]]:
    return await stats_service.daily_trend(db, current_user["id"], start_date, end_date)


@router.get("/monthly-report")
async def api_monthly_report(
    db: DbDep,
    current_user: UserDep,
    year: int | None = Query(default=None),
    month: int | None = Query(default=None, ge=1, le=12),
) -> dict[str, Any] | list[dict[str, Any]]:
    """
    Get monthly report. If year and month are provided, returns detailed summary.
    Otherwise returns list of all monthly summaries.
    """
    return await stats_service.monthly_summary(db, current_user["id"], year, month)


@router.get("/monthly/{year}/{month}")
async def api_monthly_detail(
    db: DbDep,
    current_user: UserDep,
    year: int = Path(description="Year (e.g., 2024)"),
    month: int = Path(description="Month (1-12)", ge=1, le=12),
) -> dict[str, Any]:
    """
    Get detailed monthly summary for a specific year and month.
    """
    result = await stats_service.monthly_summary(db, current_user["id"], year, month)
    if isinstance(result, list):
        # Should not happen if year/month provided, but handle gracefully
        return {"error": "Invalid response format"}
    return result


@router.get("/comparison")
async def api_expense_comparison(
    db: DbDep,
    current_user: UserDep,
    year: int = Query(description="Current year"),
    month: int = Query(description="Current month (1-12)", ge=1, le=12),
) -> dict[str, Any]:
    """
    Compare current month expenses with previous month.
    """
    return await stats_service.get_expense_comparison(db, current_user["id"], year, month)


@router.get("/budget-vs-actual")
async def api_budget_vs_actual(
    db: DbDep,
    current_user: UserDep,
) -> list[dict[str, Any]]:
    return await stats_service.budget_vs_actual(db, current_user["id"])


