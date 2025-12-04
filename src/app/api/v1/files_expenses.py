from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies import get_current_user
from ...core.db.database import async_get_db
from ...crud.crud_expense import crud_expenses
from ...services.file_operations_expense import export_expenses_to_csv, import_expenses_from_csv

router = APIRouter(prefix="/files", tags=["files"])

UserDep = Annotated[dict, Depends(get_current_user)]
DbDep = Annotated[AsyncSession, Depends(async_get_db)]


@router.get("/export/csv")
async def export_csv(
    db: DbDep,
    current_user: UserDep = Depends(),
) -> StreamingResponse:
    expenses = await crud_expenses.list(db, user_id=current_user["id"])
    csv_bytes = await export_expenses_to_csv(db, current_user["id"], expenses)
    return StreamingResponse(
        iter([csv_bytes]),
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="expenses.csv"',
        },
    )


@router.post("/import/csv")
async def import_csv(
    db: DbDep,
    current_user: UserDep = Depends(),
    file: UploadFile = File(...),
) -> dict:
    try:
        content = await file.read()
        count = await import_expenses_from_csv(db, current_user["id"], content)
        return {"imported": count}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


