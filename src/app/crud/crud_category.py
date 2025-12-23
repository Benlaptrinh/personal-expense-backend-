"""
CRUD operations for Category model.
"""
from collections.abc import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..exceptions.expense_exceptions import CategoryHasExpensesException
from ..models.category import Category
from ..models.expense import Expense
from ..schemas.category import CategoryCreate, CategoryUpdate


class CrudCategory:
    """CRUD operations for Category."""

    async def list(self, db: AsyncSession) -> Sequence[Category]:
        """
        List all categories.

        Args:
            db: Database session

        Returns:
            Sequence of Category objects
        """
        stmt: Select[tuple[Category]] = select(Category).order_by(Category.id)
        result = await db.execute(stmt)
        return result.scalars().all()

    async def create(self, db: AsyncSession, obj_in: CategoryCreate) -> Category:
        """
        Create a new category.

        Args:
            db: Database session
            obj_in: Category creation data

        Returns:
            Created Category object

        Raises:
            ValueError: If category name already exists
        """
        try:
            db_obj = Category(**obj_in.model_dump())
            db.add(db_obj)
            await db.commit()
            await db.refresh(db_obj)
            return db_obj
        except IntegrityError as e:
            await db.rollback()
            # Check if it's a unique constraint violation
            error_msg = str(e.orig) if hasattr(e, "orig") else str(e)
            if "UNIQUE constraint" in error_msg or "unique" in error_msg.lower() or "duplicate" in error_msg.lower():
                raise ValueError(f"Category with name '{obj_in.name}' already exists") from e
            raise
        except Exception:
            await db.rollback()
            raise

    async def update(self, db: AsyncSession, db_obj: Category, obj_in: CategoryUpdate) -> Category:
        """
        Update a category.

        Args:
            db: Database session
            db_obj: Category to update
            obj_in: Category update data

        Returns:
            Updated Category object

        Raises:
            ValueError: If category name already exists
        """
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
            error_msg = str(e.orig) if hasattr(e, "orig") else str(e)
            if "UNIQUE constraint" in error_msg or "unique" in error_msg.lower() or "duplicate" in error_msg.lower():
                name = data.get("name", db_obj.name)
                raise ValueError(f"Category with name '{name}' already exists") from e
            raise
        except Exception:
            await db.rollback()
            raise

    async def get(self, db: AsyncSession, category_id: int) -> Category | None:
        """
        Get a category by ID.

        Args:
            db: Database session
            category_id: Category ID

        Returns:
            Category object or None if not found
        """
        stmt: Select[tuple[Category]] = select(Category).where(Category.id == category_id)
        result = await db.execute(stmt)
        return result.scalars().first()

    async def get_by_name(self, db: AsyncSession, name: str) -> Category | None:
        """
        Get a category by name.

        Args:
            db: Database session
            name: Category name

        Returns:
            Category object or None if not found
        """
        stmt: Select[tuple[Category]] = select(Category).where(Category.name == name)
        result = await db.execute(stmt)
        return result.scalars().first()

    async def get_with_expense_count(self, db: AsyncSession) -> Sequence[tuple[Category, int]]:
        """
        Get all categories with their expense counts.

        Args:
            db: Database session

        Returns:
            Sequence of tuples (Category, expense_count)
        """
        stmt = (
            select(Category, func.count(Expense.id).label("expense_count"))
            .outerjoin(Expense, Expense.category_id == Category.id)
            .group_by(Category.id)
            .order_by(Category.id)
        )
        result = await db.execute(stmt)
        return result.all()

    async def delete(self, db: AsyncSession, db_obj: Category) -> None:
        """
        Delete a category.

        Args:
            db: Database session
            db_obj: Category to delete

        Raises:
            CategoryHasExpensesException: If category has associated expenses
        """
        # Check if category has expenses
        expense_count = await db.scalar(
            select(func.count(Expense.id)).where(Expense.category_id == db_obj.id)
        )
        if expense_count and expense_count > 0:
            raise CategoryHasExpensesException(
                f"Cannot delete category '{db_obj.name}' with {expense_count} associated expenses"
            )

        try:
            await db.delete(db_obj)
            await db.commit()
        except Exception:
            await db.rollback()
            raise


# Create singleton instance
crud_category = CrudCategory()
