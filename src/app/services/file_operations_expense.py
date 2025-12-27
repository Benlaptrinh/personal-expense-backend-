from __future__ import annotations

import csv
import io
from collections.abc import Iterable
from datetime import date, datetime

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

    Raises:
        ImportError: If openpyxl is not installed
        RuntimeError: If Excel file creation fails
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError as e:
        raise ImportError(
            "openpyxl is required for Excel export. Install it with: pip install openpyxl"
        ) from e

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
    # Use extract() for database-agnostic date extraction
    # Process results in Python for better compatibility
    monthly_stmt = (
        select(
            func.extract("year", Expense.date).label("year"),
            func.extract("month", Expense.date).label("month"),
            func.count(Expense.id).label("transaction_count"),
            func.sum(Expense.amount).label("monthly_total"),
            func.avg(Expense.amount).label("avg_amount"),
        )
        .where(Expense.user_id == user_id)
        .group_by(
            func.extract("year", Expense.date),
            func.extract("month", Expense.date),
        )
        .order_by(
            func.extract("year", Expense.date),
            func.extract("month", Expense.date),
        )
    )
    if start_date is not None:
        monthly_stmt = monthly_stmt.where(Expense.date >= start_date)
    if end_date is not None:
        monthly_stmt = monthly_stmt.where(Expense.date <= end_date)

    try:
        monthly_result = await db.execute(monthly_stmt)
        monthly_rows = monthly_result.all()

        for row in monthly_rows:
            try:
                year, month, tx_count, total, avg = row
                # Extract returns numeric values (Decimal/float), convert to int
                # Handle different numeric types from database
                if year is not None:
                    year_val = int(float(str(year)))
                else:
                    year_val = 0

                if month is not None:
                    month_val = int(float(str(month)))
                else:
                    month_val = 0

                month_str = f"{year_val}-{month_val:02d}"
                ws_monthly.append([month_str, int(tx_count), float(total or 0), float(avg or 0)])
            except (ValueError, TypeError, AttributeError):
                # Skip invalid rows
                continue
    except Exception:
        # If monthly summary fails, continue without it
        # Don't fail the entire export
        pass

    # Save to bytes
    buffer = io.BytesIO()
    try:
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    except Exception as e:
        raise RuntimeError(f"Failed to save Excel workbook: {str(e)}") from e


async def generate_excel_template(db: AsyncSession) -> bytes:
    """
    Generate Excel template file with headers only (clean template).
    Instructions and categories are in separate sheets.

    Args:
        db: Database session

    Returns:
        Excel file as bytes with template structure
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError as e:
        raise ImportError(
            "openpyxl is required for Excel template. Install it with: pip install openpyxl"
        ) from e

    wb = Workbook()
    
    # ===== Sheet 1: Expenses (Main data sheet) =====
    ws_expenses = wb.active
    ws_expenses.title = "Expenses"

    # Define headers
    headers = ["Amount", "Category ID", "Date", "Description", "Is Recurring"]
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    # Write headers only (no example data - user can add their own)
    for col_idx, header in enumerate(headers, start=1):
        cell = ws_expenses.cell(row=1, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Auto-adjust column widths for headers
    column_widths = {"A": 15, "B": 12, "C": 12, "D": 40, "E": 15}
    for col_letter, width in column_widths.items():
        ws_expenses.column_dimensions[col_letter].width = width

    # Freeze header row
    ws_expenses.freeze_panes = "A2"

    # ===== Sheet 2: Instructions =====
    ws_instructions = wb.create_sheet("Instructions")
    
    instructions_data = [
        ["Excel Import Template - Instructions", ""],
        ["", ""],
        ["Field Requirements:", ""],
        ["", ""],
        ["1. Amount", "Must be a positive number (in VND). Maximum: 1,000,000,000 VND"],
        ["2. Category ID", "Must be a valid category ID. See 'Categories' sheet for available IDs"],
        ["3. Date", "Format: YYYY-MM-DD (e.g., 2025-12-27). Cannot be in the future"],
        ["4. Description", "Required field. Maximum 200 characters"],
        ["5. Is Recurring", "Optional. Use 'Yes' or 'No' (defaults to 'No' if empty)"],
        ["", ""],
        ["How to Use:", ""],
        ["", ""],
        ["1. Go to 'Expenses' sheet"],
        ["2. Start adding your expense data from row 2 (row 1 contains headers)"],
        ["3. Fill in all required fields: Amount, Category ID, Date, Description"],
        ["4. Optionally fill 'Is Recurring' field"],
        ["5. Save the file"],
        ["6. Upload the file using the Import function"],
        ["", ""],
        ["Notes:", ""],
        ["- You can delete rows or add as many rows as needed"],
        ["- Make sure Category IDs match the ones in 'Categories' sheet"],
        ["- Dates must be in YYYY-MM-DD format"],
        ["- Invalid rows will be skipped with error messages"],
    ]

    for row_idx, row_data in enumerate(instructions_data, start=1):
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws_instructions.cell(row=row_idx, column=col_idx, value=value)
            if row_idx == 1:  # Title
                cell.font = Font(bold=True, size=14)
            elif row_idx in [3, 11]:  # Section headers
                cell.font = Font(bold=True, size=12)
            elif col_idx == 1 and row_idx >= 5 and row_idx <= 9:  # Field names
                cell.font = Font(bold=True)

    # Auto-adjust column widths
    ws_instructions.column_dimensions["A"].width = 20
    ws_instructions.column_dimensions["B"].width = 60

    # ===== Sheet 3: Categories =====
    ws_categories = wb.create_sheet("Categories")
    
    # Get available categories
    from ..models.category import Category

    cat_result = await db.execute(select(Category.id, Category.name).order_by(Category.id))
    categories = cat_result.all()

    # Headers
    ws_categories.cell(row=1, column=1, value="Category ID").font = Font(bold=True)
    ws_categories.cell(row=1, column=2, value="Category Name").font = Font(bold=True)
    ws_categories.cell(row=1, column=1).fill = header_fill
    ws_categories.cell(row=1, column=2).fill = header_fill
    ws_categories.cell(row=1, column=1).font = header_font
    ws_categories.cell(row=1, column=2).font = header_font

    # Category data
    if categories:
        for idx, (cat_id, cat_name) in enumerate(categories, start=2):
            ws_categories.cell(row=idx, column=1, value=cat_id)
            ws_categories.cell(row=idx, column=2, value=cat_name)
    else:
        ws_categories.cell(row=2, column=1, value="No categories available")
        ws_categories.merge_cells("A2:B2")

    # Auto-adjust column widths
    ws_categories.column_dimensions["A"].width = 15
    ws_categories.column_dimensions["B"].width = 30

    # Freeze header row
    ws_categories.freeze_panes = "A2"

    # Set active sheet to Expenses
    wb.active = ws_expenses

    # Save to bytes
    buffer = io.BytesIO()
    try:
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    except Exception as e:
        raise RuntimeError(f"Failed to save Excel template: {str(e)}") from e


async def import_expenses_from_excel(
    db: AsyncSession,
    user_id: int,
    content: bytes,
) -> dict[str, int | list[str]]:
    """
    Import expenses from Excel file content.

    Args:
        db: Database session
        user_id: User ID
        content: Excel file content as bytes

    Returns:
        Dict with 'imported' count, 'failed' count, and 'errors' list

    Raises:
        ValueError: If file format is invalid or data validation fails
    """
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise ImportError("openpyxl is required for Excel import. Install it with: pip install openpyxl")

    try:
        # Load workbook from bytes
        buffer = io.BytesIO(content)
        wb = load_workbook(buffer, read_only=True, data_only=True)

        # Try to read from "All Expenses" sheet first, then first sheet
        if "All Expenses" in wb.sheetnames:
            ws = wb["All Expenses"]
        else:
            ws = wb.active

        # Read headers (first row)
        headers = []
        for cell in ws[1]:
            headers.append(cell.value.lower().strip() if cell.value else "")

        # Map headers to our field names
        header_map: dict[str, str] = {}
        for idx, header in enumerate(headers):
            header_lower = header.lower()
            if "amount" in header_lower:
                header_map["amount"] = headers[idx]
            elif "category" in header_lower and "id" in header_lower:
                header_map["category_id"] = headers[idx]
            elif "date" in header_lower:
                header_map["date"] = headers[idx]
            elif "description" in header_lower:
                header_map["description"] = headers[idx]
            elif "recurring" in header_lower:
                header_map["is_recurring"] = headers[idx]

        # Validate required columns
        required_fields = {"amount", "category_id", "date", "description"}
        missing_fields = required_fields - set(header_map.keys())
        if missing_fields:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing_fields))}")

        # Read data rows
        to_add: list[Expense] = []
        errors: list[str] = []
        row_num = 2  # Start from row 2 (after header)

        for row in ws.iter_rows(min_row=2, values_only=False):
            try:
                # Extract values based on header mapping
                row_data: dict[str, any] = {}
                for idx, cell in enumerate(row):
                    if idx < len(headers) and headers[idx] in header_map.values():
                        # Find the key for this header
                        for key, header_name in header_map.items():
                            if headers[idx] == header_name:
                                row_data[key] = cell.value
                                break

                # Validate and parse data
                amount = row_data.get("amount")
                if amount is None:
                    errors.append(f"Row {row_num}: Missing amount")
                    row_num += 1
                    continue

                try:
                    amount = float(amount)
                    if amount <= 0:
                        errors.append(f"Row {row_num}: Amount must be > 0")
                        row_num += 1
                        continue
                except (ValueError, TypeError):
                    errors.append(f"Row {row_num}: Invalid amount value: {amount}")
                    row_num += 1
                    continue

                category_id = row_data.get("category_id")
                if category_id is None:
                    errors.append(f"Row {row_num}: Missing category_id")
                    row_num += 1
                    continue

                try:
                    category_id = int(category_id)
                except (ValueError, TypeError):
                    errors.append(f"Row {row_num}: Invalid category_id value: {category_id}")
                    row_num += 1
                    continue

                # Validate category exists
                from ..crud.crud_category import crud_category

                category = await crud_category.get(db, category_id)
                if not category:
                    errors.append(f"Row {row_num}: Category ID {category_id} does not exist")
                    row_num += 1
                    continue

                date_value = row_data.get("date")
                if date_value is None:
                    errors.append(f"Row {row_num}: Missing date")
                    row_num += 1
                    continue

                # Handle different date formats
                try:
                    if isinstance(date_value, datetime):
                        parsed_date = date_value.date()
                    elif isinstance(date_value, date):
                        parsed_date = date_value
                    elif isinstance(date_value, str):
                        # Try ISO format first
                        try:
                            parsed_date = datetime.fromisoformat(date_value.replace("Z", "+00:00")).date()
                        except ValueError:
                            # Try common date formats
                            for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d"]:
                                try:
                                    parsed_date = datetime.strptime(date_value.strip(), fmt).date()
                                    break
                                except ValueError:
                                    continue
                            else:
                                raise ValueError(f"Unsupported date format: {date_value}")
                    else:
                        # Try to parse as string
                        parsed_date = datetime.strptime(str(date_value), "%Y-%m-%d").date()

                    # Validate date not in future
                    if parsed_date > date.today():
                        errors.append(f"Row {row_num}: Date cannot be in the future: {parsed_date}")
                        row_num += 1
                        continue

                except (ValueError, AttributeError, TypeError) as e:
                    errors.append(f"Row {row_num}: Invalid date format: {date_value} - {str(e)}")
                    row_num += 1
                    continue

                description = row_data.get("description")
                if not description or not str(description).strip():
                    errors.append(f"Row {row_num}: Missing description")
                    row_num += 1
                    continue
                description = str(description).strip()

                # Validate description length
                if len(description) > 200:
                    errors.append(f"Row {row_num}: Description exceeds 200 characters (length: {len(description)})")
                    row_num += 1
                    continue

                # Validate amount range
                if amount > 1_000_000_000:
                    errors.append(f"Row {row_num}: Amount exceeds maximum value (1,000,000,000 VND)")
                    row_num += 1
                    continue

                # Parse is_recurring (optional)
                is_recurring = False
                recurring_value = row_data.get("is_recurring")
                if recurring_value is not None:
                    recurring_str = str(recurring_value).lower().strip()
                    is_recurring = recurring_str in {"1", "true", "yes", "y", "recurring"}

                # Create expense
                expense = Expense(
                    user_id=user_id,
                    amount=amount,
                    category_id=category_id,
                    date=parsed_date,
                    description=description,
                    is_recurring=is_recurring,
                )
                to_add.append(expense)
                row_num += 1

            except Exception as exc:  # noqa: BLE001
                errors.append(f"Row {row_num}: Error processing row - {str(exc)}")
                row_num += 1
                continue

        # Commit all valid expenses
        if to_add:
            db.add_all(to_add)
            await db.commit()

        return {
            "imported": len(to_add),
            "failed": len(errors),
            "errors": errors,
        }

    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Failed to import Excel file: {str(exc)}") from exc


