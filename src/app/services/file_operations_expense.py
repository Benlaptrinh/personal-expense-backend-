from __future__ import annotations

import csv
import io
from datetime import date, datetime
from typing import Iterable

from sqlalchemy.ext.asyncio import AsyncSession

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


