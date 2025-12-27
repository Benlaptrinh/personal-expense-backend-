from collections.abc import Sequence
from datetime import date
from typing import Any

from sqlalchemy import Select, func, select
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
    """
    Get expenses grouped by category with totals, counts, and percentages.

    Args:
        db: Database session
        user_id: User ID
        start_date: Optional start date filter
        end_date: Optional end date filter

    Returns:
        List of dicts with category_name, total, count, and percentage
    """
    # Get total for percentage calculation
    total_stmt = select(func.sum(Expense.amount)).where(Expense.user_id == user_id)
    if start_date is not None:
        total_stmt = total_stmt.where(Expense.date >= start_date)
    if end_date is not None:
        total_stmt = total_stmt.where(Expense.date <= end_date)
    total_result = await db.execute(total_stmt)
    grand_total = float(total_result.scalar_one_or_none() or 0)

    stmt: Select[tuple[str, float, int]] = (
        select(
            Category.name,
            func.sum(Expense.amount).label("total"),
            func.count(Expense.id).label("count"),
        )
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
    rows: Sequence[tuple[str, float, int]] = result.all()

    output = []
    for name, total, count in rows:
        percentage = (float(total) / grand_total * 100) if grand_total > 0 else 0.0
        output.append(
            {
                "category_name": name,
                "total": float(total),
                "count": int(count),
                "percentage": round(percentage, 2),
            }
        )
    return output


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
    year: int | None = None,
    month: int | None = None,
) -> dict[str, Any] | list[dict[str, Any]]:
    """
    Get monthly summary. If year and month are provided, returns detailed summary for that month.
    Otherwise returns list of all monthly summaries.

    Args:
        db: Database session
        user_id: User ID
        year: Optional year filter
        month: Optional month filter (1-12)

    Returns:
        If year/month provided: dict with total, by_category, top_5_expenses, daily_totals
        Otherwise: list of monthly summaries
    """
    if year is not None and month is not None:
        # Return detailed summary for specific month
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)

        # Total for the month
        total_stmt = (
            select(func.sum(Expense.amount))
            .where(Expense.user_id == user_id)
            .where(Expense.date >= start_date)
            .where(Expense.date < end_date)
        )
        total_result = await db.execute(total_stmt)
        monthly_total = float(total_result.scalar_one_or_none() or 0)

        # By category
        by_category_stmt = (
            select(
                Category.name,
                func.sum(Expense.amount).label("total"),
                func.count(Expense.id).label("count"),
            )
            .join(Expense, Expense.category_id == Category.id)
            .where(Expense.user_id == user_id)
            .where(Expense.date >= start_date)
            .where(Expense.date < end_date)
            .group_by(Category.name)
            .order_by(func.sum(Expense.amount).desc())
        )
        by_category_result = await db.execute(by_category_stmt)
        by_category = [
            {
                "category_name": name,
                "total": float(total),
                "count": int(count),
            }
            for name, total, count in by_category_result.all()
        ]

        # Top 5 expenses
        top_5_stmt = (
            select(Expense.id, Expense.amount, Expense.date, Expense.description, Category.name.label("category_name"))
            .join(Category, Expense.category_id == Category.id)
            .where(Expense.user_id == user_id)
            .where(Expense.date >= start_date)
            .where(Expense.date < end_date)
            .order_by(Expense.amount.desc())
            .limit(5)
        )
        top_5_result = await db.execute(top_5_stmt)
        top_5_expenses = [
            {
                "id": exp_id,
                "amount": float(amt),
                "date": exp_date.isoformat(),
                "description": desc,
                "category_name": cat_name,
            }
            for exp_id, amt, exp_date, desc, cat_name in top_5_result.all()
        ]

        # Daily totals
        daily_stmt = (
            select(Expense.date, func.sum(Expense.amount).label("total"))
            .where(Expense.user_id == user_id)
            .where(Expense.date >= start_date)
            .where(Expense.date < end_date)
            .group_by(Expense.date)
            .order_by(Expense.date)
        )
        daily_result = await db.execute(daily_stmt)
        daily_totals = [
            {"date": d.isoformat(), "total": float(total)} for d, total in daily_result.all()
        ]

        return {
            "total": monthly_total,
            "by_category": by_category,
            "top_5_expenses": top_5_expenses,
            "daily_totals": daily_totals,
        }

    # Return list of all monthly summaries
    # Use extract() for database-agnostic date extraction
    stmt = (
        select(
            func.extract("year", Expense.date).label("year"),
            func.extract("month", Expense.date).label("month"),
            func.count(Expense.id).label("transaction_count"),
            func.sum(Expense.amount).label("monthly_total"),
            func.avg(Expense.amount).label("avg_amount"),
        )
        .where(Expense.user_id == user_id)
        .group_by(func.extract("year", Expense.date), func.extract("month", Expense.date))
        .order_by(func.extract("year", Expense.date), func.extract("month", Expense.date))
    )
    result = await db.execute(stmt)
    rows = result.all()
    return [
        {
            "month": f"{int(year)}-{int(month):02d}",
            "transaction_count": int(tx_count),
            "monthly_total": float(total),
            "avg_amount": float(avg),
        }
        for year, month, tx_count, total, avg in rows
    ]


async def get_expense_comparison(
    db: AsyncSession,
    user_id: int,
    current_year: int,
    current_month: int,
) -> dict[str, Any]:
    """
    Compare current month expenses with previous month.

    Args:
        db: Database session
        user_id: User ID
        current_year: Current year
        current_month: Current month (1-12)

    Returns:
        Dict with current_total, previous_total, change_percentage, change_amount
    """
    from datetime import date

    # Current month
    if current_month == 12:
        current_start = date(current_year, 12, 1)
        current_end = date(current_year + 1, 1, 1)
    else:
        current_start = date(current_year, current_month, 1)
        current_end = date(current_year, current_month + 1, 1)

    # Previous month
    if current_month == 1:
        prev_start = date(current_year - 1, 12, 1)
        prev_end = date(current_year, 1, 1)
    else:
        prev_start = date(current_year, current_month - 1, 1)
        prev_end = date(current_year, current_month, 1)

    # Get current month total
    current_stmt = (
        select(func.sum(Expense.amount))
        .where(Expense.user_id == user_id)
        .where(Expense.date >= current_start)
        .where(Expense.date < current_end)
    )
    current_result = await db.execute(current_stmt)
    current_total = float(current_result.scalar_one_or_none() or 0)

    # Get previous month total
    prev_stmt = (
        select(func.sum(Expense.amount))
        .where(Expense.user_id == user_id)
        .where(Expense.date >= prev_start)
        .where(Expense.date < prev_end)
    )
    prev_result = await db.execute(prev_stmt)
    previous_total = float(prev_result.scalar_one_or_none() or 0)

    # Calculate change
    change_amount = current_total - previous_total
    change_percentage = (change_amount / previous_total * 100) if previous_total > 0 else 0.0

    return {
        "current_total": current_total,
        "previous_total": previous_total,
        "change_percentage": round(change_percentage, 2),
        "change_amount": round(change_amount, 2),
    }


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


