from __future__ import annotations

import csv
import io
from datetime import date, datetime
from typing import Iterable

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.category import Category
from ..models.expense import Expense


EXPORT_FIELDS = ["amount", "category_id", "date", "description", "is_recurring"]


async def export_expenses_to_csv(
    db: AsyncSession,
    user_id: int,
    expenses: Iterable[Expense],
) -> bytes:
    """Serialize a list of expenses to CSV bytes."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=EXPORT_FIELDS)
    writer.writeheader()

    for e in expenses:
        writer.writerow(
            {
                "amount": float(e.amount),
                "category_id": e.category_id,
                "date": e.date.isoformat(),
                "description": e.description,
                "is_recurring": bool(e.is_recurring),
            }
        )

    return buffer.getvalue().encode("utf-8")


async def import_expenses_from_csv(
    db: AsyncSession,
    user_id: int,
    content: bytes,
) -> int:
    """Import expenses from CSV content for a given user."""
    text = content.decode("utf-8")
    buffer = io.StringIO(text)
    reader = csv.DictReader(buffer)

    required_columns = {"amount", "category_id", "date", "description"}
    if not required_columns.issubset(reader.fieldnames or []):
        missing = required_columns - set(reader.fieldnames or [])
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    to_add: list[Expense] = []
    for row in reader:
        try:
            amount = float(row["amount"])
            if amount <= 0:
                raise ValueError("amount must be > 0")

            category_id = int(row["category_id"])
            parsed_date = datetime.fromisoformat(row["date"]).date()
            description = row["description"]
            is_recurring = str(row.get("is_recurring", "false")).lower() in {"1", "true", "yes"}
        except Exception as exc:  # noqa: BLE001
            raise ValueError(f"Invalid row data: {row!r} - {exc}") from exc

        expense = Expense(
            user_id=user_id,
            amount=amount,
            category_id=category_id,
            date=parsed_date,
            description=description,
            is_recurring=is_recurring,
        )
        to_add.append(expense)

    db.add_all(to_add)
    await db.commit()
    return len(to_add)


async def export_expenses_to_excel(
    db: AsyncSession,
    user_id: int,
    expenses: Iterable[Expense],
    start_date: date | None = None,
    end_date: date | None = None,
) -> bytes:
    """
    Export expenses to Excel format with multiple sheets:
    - All Expenses
    - By Category summary
    - Monthly Summary

    Args:
        db: Database session
        user_id: User ID
        expenses: Iterable of Expense objects
        start_date: Optional start date filter
        end_date: Optional end date filter

    Returns:
        Excel file as bytes
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError:
        raise ImportError("openpyxl is required for Excel export. Install it with: pip install openpyxl")

    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet

    # Sheet 1: All Expenses
    ws_expenses = wb.create_sheet("All Expenses")
    headers = ["ID", "Amount", "Category", "Date", "Description", "Is Recurring"]
    ws_expenses.append(headers)

    # Style header row
    for cell in ws_expenses[1]:
        cell.font = Font(bold=True)

    # Get category names
    category_map: dict[int, str] = {}
    cat_result = await db.execute(select(Category.id, Category.name))
    for cat_id, cat_name in cat_result.all():
        category_map[cat_id] = cat_name

    # Add expense rows
    for expense in expenses:
        ws_expenses.append(
            [
                expense.id,
                float(expense.amount),
                category_map.get(expense.category_id, f"Category {expense.category_id}"),
                expense.date.isoformat(),
                expense.description,
                "Yes" if expense.is_recurring else "No",
            ]
        )

    # Sheet 2: By Category Summary
    ws_category = wb.create_sheet("By Category")
    category_headers = ["Category", "Total Amount", "Count", "Percentage"]
    ws_category.append(category_headers)

    # Style header row
    for cell in ws_category[1]:
        cell.font = Font(bold=True)

    # Get category summary
    stmt = (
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
    rows = result.all()

    # Calculate total for percentage
    total_stmt = select(func.sum(Expense.amount)).where(Expense.user_id == user_id)
    if start_date is not None:
        total_stmt = total_stmt.where(Expense.date >= start_date)
    if end_date is not None:
        total_stmt = total_stmt.where(Expense.date <= end_date)
    total_result = await db.execute(total_stmt)
    grand_total = float(total_result.scalar_one_or_none() or 0)

    for name, total, count in rows:
        percentage = (float(total) / grand_total * 100) if grand_total > 0 else 0.0
        ws_category.append([name, float(total), int(count), round(percentage, 2)])

    # Sheet 3: Monthly Summary
    ws_monthly = wb.create_sheet("Monthly Summary")
    monthly_headers = ["Month", "Transaction Count", "Monthly Total", "Average Amount"]
    ws_monthly.append(monthly_headers)

    # Style header row
    for cell in ws_monthly[1]:
        cell.font = Font(bold=True)

    # Get monthly summary
    from sqlalchemy import text

    monthly_stmt = (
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
    if start_date is not None:
        monthly_stmt = monthly_stmt.where(Expense.date >= start_date)
    if end_date is not None:
        monthly_stmt = monthly_stmt.where(Expense.date <= end_date)

    monthly_result = await db.execute(monthly_stmt)
    monthly_rows = monthly_result.all()

    for month, tx_count, total, avg in monthly_rows:
        ws_monthly.append([month, int(tx_count), float(total), float(avg)])

    # Save to bytes
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


