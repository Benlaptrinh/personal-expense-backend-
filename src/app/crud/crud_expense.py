from datetime import date
from typing import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.budget import Budget
from ..models.category import Category
from ..models.expense import Expense
from ..schemas.budget import BudgetCreate, BudgetRead, BudgetUpdate
from ..schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from ..schemas.expense import ExpenseCreate, ExpenseRead, ExpenseUpdate


class CrudCategory:
    async def list(self, db: AsyncSession) -> Sequence[Category]:
        stmt: Select[tuple[Category]] = select(Category).order_by(Category.id)
        result = await db.execute(stmt)
        return result.scalars().all()

    async def create(self, db: AsyncSession, obj_in: CategoryCreate) -> Category:
        try:
            db_obj = Category(**obj_in.model_dump())
            db.add(db_obj)
            await db.commit()
            await db.refresh(db_obj)
            return db_obj
        except IntegrityError as e:
            await db.rollback()
            # Check if it's a unique constraint violation
            error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
            if "UNIQUE constraint" in error_msg or "unique" in error_msg.lower() or "duplicate" in error_msg.lower():
                raise ValueError(f"Category with name '{obj_in.name}' already exists") from e
            raise
        except Exception as e:
            await db.rollback()
            raise

    async def update(self, db: AsyncSession, db_obj: Category, obj_in: CategoryUpdate) -> Category:
        try:
            data = obj_in.model_dump(exclude_unset=True)
            for field, value in data.items():
                setattr(db_obj, field, value)
            db.add(db_obj)
            await db.commit()
            await db.refresh(db_obj)
            return db_obj
        except IntegrityError as e:
            await db.rollback()
            error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
            if "UNIQUE constraint" in error_msg or "unique" in error_msg.lower() or "duplicate" in error_msg.lower():
                name = data.get("name", db_obj.name)
                raise ValueError(f"Category with name '{name}' already exists") from e
            raise
        except Exception as e:
            await db.rollback()
            raise

    async def get(self, db: AsyncSession, category_id: int) -> Category | None:
        stmt: Select[tuple[Category]] = select(Category).where(Category.id == category_id)
        result = await db.execute(stmt)
        return result.scalars().first()

    async def delete(self, db: AsyncSession, db_obj: Category) -> None:
        try:
            await db.delete(db_obj)
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise


class CrudExpense:
    async def create(self, db: AsyncSession, user_id: int, obj_in: ExpenseCreate) -> Expense:
        data = obj_in.model_dump()
        db_obj = Expense(user_id=user_id, **data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def list(
        self,
        db: AsyncSession,
        user_id: int,
        category_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> Sequence[Expense]:
        stmt: Select[tuple[Expense]] = select(Expense).where(Expense.user_id == user_id)
        if category_id is not None:
            stmt = stmt.where(Expense.category_id == category_id)
        if start_date is not None:
            stmt = stmt.where(Expense.date >= start_date)
        if end_date is not None:
            stmt = stmt.where(Expense.date <= end_date)
        stmt = stmt.order_by(Expense.date.desc(), Expense.id.desc())
        result = await db.execute(stmt)
        return result.scalars().all()

    async def get(self, db: AsyncSession, expense_id: int, user_id: int) -> Expense | None:
        stmt: Select[tuple[Expense]] = select(Expense).where(
            Expense.id == expense_id,
            Expense.user_id == user_id,
        )
        result = await db.execute(stmt)
        return result.scalars().first()

    async def update(self, db: AsyncSession, db_obj: Expense, obj_in: ExpenseUpdate) -> Expense:
        data = obj_in.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, db_obj: Expense) -> None:
        await db.delete(db_obj)
        await db.commit()

    async def get_total(
        self,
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


class CrudBudget:
    async def create(self, db: AsyncSession, user_id: int, obj_in: BudgetCreate) -> Budget:
        db_obj = Budget(user_id=user_id, **obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def list(self, db: AsyncSession, user_id: int) -> Sequence[Budget]:
        stmt: Select[tuple[Budget]] = select(Budget).where(Budget.user_id == user_id).order_by(Budget.id)
        result = await db.execute(stmt)
        return result.scalars().all()

    async def get(self, db: AsyncSession, budget_id: int, user_id: int) -> Budget | None:
        stmt: Select[tuple[Budget]] = select(Budget).where(Budget.id == budget_id, Budget.user_id == user_id)
        result = await db.execute(stmt)
        return result.scalars().first()

    async def update(self, db: AsyncSession, db_obj: Budget, obj_in: BudgetUpdate) -> Budget:
        data = obj_in.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, db_obj: Budget) -> None:
        await db.delete(db_obj)
        await db.commit()


crud_categories = CrudCategory()
crud_expenses = CrudExpense()
crud_budgets = CrudBudget()


