from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ExpenseBase(BaseModel):
    amount: float = Field(gt=0, le=1_000_000_000)
    category_id: int
    date: date
    description: str = Field(min_length=1, max_length=200)
    is_recurring: bool = False

    @field_validator("date")
    @classmethod
    def validate_date(cls, v: date) -> date:
        from datetime import date as _date

        if v > _date.today():
            raise ValueError("Date cannot be in the future")
        return v


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0, le=1_000_000_000)
    category_id: Optional[int] = None
    date: Optional[date] = None
    description: Optional[str] = Field(default=None, min_length=1, max_length=200)
    is_recurring: Optional[bool] = None


class ExpenseRead(ExpenseBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

