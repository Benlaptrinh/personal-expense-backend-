from datetime import date
from typing import Any, Sequence

from sqlalchemy import Select, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.budget import Budget
from ..models.category import Category
from ..models.expense import Expense


async def total_expenses(
    db: AsyncSession,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None,
) -> float:
    stmt = select(func.sum(Expense.amount)).where(Expense.user_id == user_id)
    if start_date is not None:
        stmt = stmt.where(Expense.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Expense.date <= end_date)
    result = await db.execute(stmt)
    total = result.scalar_one_or_none()
    return float(total or 0)


async def expenses_by_category(
    db: AsyncSession,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None,
) -> list[dict[str, Any]]:
    stmt: Select[tuple[str, float]] = (
        select(Category.name, func.sum(Expense.amount).label("total"))
        .join(Expense, Expense.category_id == Category.id)
        .where(Expense.user_id == user_id)
        .group_by(Category.name)
        .order_by(func.sum(Expense.amount).desc())
    )
    if start_date is not None:
        stmt = stmt.where(Expense.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Expense.date <= end_date)

    result = await db.execute(stmt)
    rows: Sequence[tuple[str, float]] = result.all()
    return [{"category": name, "total": float(total)} for name, total in rows]


async def daily_trend(
    db: AsyncSession,
    user_id: int,
    start_date: date | None = None,
    end_date: date | None = None,
) -> list[dict[str, Any]]:
    stmt = (
        select(Expense.date, func.sum(Expense.amount).label("total"))
        .where(Expense.user_id == user_id)
        .group_by(Expense.date)
        .order_by(Expense.date)
    )
    if start_date is not None:
        stmt = stmt.where(Expense.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Expense.date <= end_date)

    result = await db.execute(stmt)
    rows: Sequence[tuple[date, float]] = result.all()
    return [{"date": d.isoformat(), "total": float(total)} for d, total in rows]


async def monthly_summary(
    db: AsyncSession,
    user_id: int,
) -> list[dict[str, Any]]:
    # Use SQL expression to keep compatibility with Postgres
    stmt = (
        select(
            func.to_char(Expense.date, "YYYY-MM").label("month"),
            func.count(Expense.id).label("transaction_count"),
            func.sum(Expense.amount).label("monthly_total"),
            func.avg(Expense.amount).label("avg_amount"),
        )
        .where(Expense.user_id == user_id)
        .group_by(func.to_char(Expense.date, "YYYY-MM"))
        .order_by(text("month"))
    )
    result = await db.execute(stmt)
    rows = result.all()
    return [
        {
            "month": month,
            "transaction_count": int(tx_count),
            "monthly_total": float(total),
            "avg_amount": float(avg),
        }
        for month, tx_count, total, avg in rows
    ]


async def budget_vs_actual(
    db: AsyncSession,
    user_id: int,
) -> list[dict[str, Any]]:
    """Compare budget vs actual spending for a user."""
    b = Budget
    e = Expense

    stmt = (
        select(
            b.id,
            b.category_id,
            b.amount.label("budget"),
            func.coalesce(func.sum(e.amount), 0).label("spent"),
        )
        .where(b.user_id == user_id)
        .select_from(b)
        .join(
            e,
            (e.user_id == b.user_id)
            & (func.coalesce(b.category_id, e.category_id) == e.category_id)
            & (e.date.between(b.start_date, b.end_date)),
            isouter=True,
        )
        .group_by(b.id, b.category_id, b.amount)
        .order_by(b.id)
    )
    result = await db.execute(stmt)
    rows = result.all()

    # Map category names when available
    category_names: dict[int, str] = {}
    cat_result = await db.execute(select(Category.id, Category.name))
    for cid, name in cat_result.all():
        category_names[cid] = name

    output: list[dict[str, Any]] = []
    for budget_id, category_id, budget, spent in rows:
        remaining = float(budget) - float(spent or 0)
        category_name = category_names.get(category_id) if category_id is not None else None
        output.append(
            {
                "budget_id": budget_id,
                "category_id": category_id,
                "category_name": category_name,
                "budget": float(budget),
                "spent": float(spent or 0),
                "remaining": remaining,
            }
        )
    return output


