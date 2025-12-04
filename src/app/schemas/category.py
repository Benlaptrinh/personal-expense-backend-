from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class CategoryBase(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    icon: str | None = Field(default=None, max_length=10)
    color: str | None = Field(default=None, max_length=7)


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=50)
    icon: str | None = Field(default=None, max_length=10)
    color: str | None = Field(default=None, max_length=7)


class CategoryRead(CategoryBase):
    id: int

    class Config:
        from_attributes = True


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


