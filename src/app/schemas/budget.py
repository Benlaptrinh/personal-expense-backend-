from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class BudgetBase(BaseModel):
    amount: float = Field(gt=0, le=1_000_000_000)
    period_type: str = Field(pattern="^(daily|weekly|monthly|yearly)$")
    start_date: date
    end_date: date
    category_id: int | None = None

    @field_validator("end_date")
    @classmethod
    def validate_dates(cls, v: date, values: dict) -> date:
        start_date: date | None = values.get("start_date")
        if start_date and v < start_date:
            raise ValueError("end_date must be greater than or equal to start_date")
        return v


class BudgetCreate(BudgetBase):
    pass


class BudgetUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0, le=1_000_000_000)
    period_type: Optional[str] = Field(default=None, pattern="^(daily|weekly|monthly|yearly)$")
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    category_id: Optional[int] = None


class BudgetRead(BudgetBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

