from datetime import date
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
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
    current_user: UserDep = Depends(),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> dict[str, float]:
    total = await stats_service.total_expenses(db, current_user["id"], start_date, end_date)
    return {"total": total}


@router.get("/by-category")
async def api_by_category(
    db: DbDep,
    current_user: UserDep = Depends(),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> list[dict[str, Any]]:
    return await stats_service.expenses_by_category(db, current_user["id"], start_date, end_date)


@router.get("/trend")
async def api_trend(
    db: DbDep,
    current_user: UserDep = Depends(),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> list[dict[str, Any]]:
    return await stats_service.daily_trend(db, current_user["id"], start_date, end_date)


@router.get("/monthly-report")
async def api_monthly_report(
    db: DbDep,
    current_user: UserDep = Depends(),
) -> list[dict[str, Any]]:
    return await stats_service.monthly_summary(db, current_user["id"])


@router.get("/budget-vs-actual")
async def api_budget_vs_actual(
    db: DbDep,
    current_user: UserDep = Depends(),
) -> list[dict[str, Any]]:
    return await stats_service.budget_vs_actual(db, current_user["id"])


