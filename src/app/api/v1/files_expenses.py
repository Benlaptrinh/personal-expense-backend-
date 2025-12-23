from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies import get_current_user
from ...core.db.database import async_get_db
from ...crud.crud_expense import crud_expenses
from ...services.file_operations_expense import (
    export_expenses_to_csv,
    export_expenses_to_excel,
    import_expenses_from_csv,
)

router = APIRouter(prefix="/files", tags=["files"])

UserDep = Annotated[dict, Depends(get_current_user)]
DbDep = Annotated[AsyncSession, Depends(async_get_db)]


@router.get("/export/csv")
async def export_csv(
    db: DbDep,
    current_user: UserDep,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> StreamingResponse:
    """
    Export expenses to CSV format.

    Args:
        db: Database session
        current_user: Current authenticated user
        start_date: Optional start date filter
        end_date: Optional end date filter

    Returns:
        CSV file as streaming response
    """
    expenses = await crud_expenses.list(
        db,
        user_id=current_user["id"],
        start_date=start_date,
        end_date=end_date,
    )
    csv_bytes = await export_expenses_to_csv(db, current_user["id"], expenses)
    filename = f"expenses_{date.today().isoformat()}.csv"
    return StreamingResponse(
        iter([csv_bytes]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
        },
    )


@router.get("/export/excel")
async def export_excel(
    db: DbDep,
    current_user: UserDep,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> StreamingResponse:
    """
    Export expenses to Excel format with multiple sheets.

    Args:
        db: Database session
        current_user: Current authenticated user
        start_date: Optional start date filter
        end_date: Optional end date filter

    Returns:
        Excel file as streaming response
    """
    expenses = await crud_expenses.list(
        db,
        user_id=current_user["id"],
        start_date=start_date,
        end_date=end_date,
    )
    try:
        excel_bytes = await export_expenses_to_excel(
            db, current_user["id"], expenses, start_date, end_date
        )
        filename = f"expenses_{date.today().isoformat()}.xlsx"
        return StreamingResponse(
            iter([excel_bytes]),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
            },
        )
    except ImportError as exc:
        raise HTTPException(
            status_code=500,
            detail="Excel export requires openpyxl. Please install it: pip install openpyxl",
        ) from exc


@router.post("/import/csv")
async def import_csv(
    db: DbDep,
    current_user: UserDep,
    file: UploadFile = File(...),
) -> dict:
    """
    Import expenses from CSV file.

    Args:
        db: Database session
        current_user: Current authenticated user
        file: CSV file to import

    Returns:
        Dict with imported count

    Raises:
        HTTPException: If file format is invalid or import fails
    """
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV file")

    try:
        content = await file.read()
        count = await import_expenses_from_csv(db, current_user["id"], content)
        return {"imported": count, "failed": 0, "errors": []}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Failed to import CSV: {str(exc)}"
        ) from exc


