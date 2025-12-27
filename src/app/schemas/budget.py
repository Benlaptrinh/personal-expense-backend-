from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


class BudgetBase(BaseModel):
    """Base budget schema with common fields."""
    amount: float
    period_type: str
    start_date: date
    end_date: date
    category_id: int | None = None


class BudgetCreate(BudgetBase):
    """Schema for creating a budget with validation."""
    amount: float = Field(gt=0, le=1_000_000_000)
    period_type: Literal["daily", "weekly", "monthly", "yearly"] = Field(
        description="Budget period type"
    )
    start_date: date
    end_date: date
    category_id: int | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "BudgetCreate":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be greater than or equal to start_date")
        return self


class BudgetUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0, le=1_000_000_000)
    period_type: Optional[Literal["daily", "weekly", "monthly", "yearly"]] = Field(
        default=None, description="Budget period type"
    )
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    category_id: Optional[int] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "BudgetUpdate":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date must be greater than or equal to start_date")
        return self


class BudgetRead(BaseModel):
    """Schema for reading a budget from DB (no validation to avoid issues with ORM)."""
    id: int
    user_id: int
    amount: float
    period_type: str
    start_date: date
    end_date: date
    category_id: int | None = None

    class Config:
        from_attributes = True

