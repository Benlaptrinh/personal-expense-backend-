"""
Category endpoints for managing expense categories.
"""
from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies import get_current_user
from ...core.db.database import async_get_db
from ...crud.crud_category import crud_category
from ...exceptions.expense_exceptions import CategoryHasExpensesException
from ...schemas.category import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["categories"])

UserDep = Annotated[dict, Depends(get_current_user)]
DbDep = Annotated[AsyncSession, Depends(async_get_db)]


@router.get("", response_model=Sequence[CategoryRead])
async def list_categories(
    db: DbDep,
    current_user: UserDep,
) -> Sequence[CategoryRead]:
    """
    List all categories.

    Returns:
        List of all categories
    """
    categories = await crud_category.list(db)
    return [CategoryRead.model_validate(c) for c in categories]


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_in: CategoryCreate,
    db: DbDep,
    current_user: UserDep,
) -> CategoryRead:
    """
    Create a new category.

    Args:
        category_in: Category creation data
        db: Database session
        current_user: Current authenticated user

    Returns:
        Created category

    Raises:
        HTTPException: If category name already exists or validation fails
    """
    try:
        category = await crud_category.create(db, category_in)
        return CategoryRead.model_validate(category)
    except ValueError as e:
        # Handle duplicate name or validation errors from CRUD
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        ) from e
    except Exception as e:
        # Handle other unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create category: {str(e)}",
        ) from e


@router.get("/{category_id}", response_model=CategoryRead)
async def get_category(
    category_id: int,
    db: DbDep,
    current_user: UserDep,
) -> CategoryRead:
    """
    Get a category by ID.

    Args:
        category_id: Category ID
        db: Database session
        current_user: Current authenticated user

    Returns:
        Category data

    Raises:
        HTTPException: If category not found
    """
    category = await crud_category.get(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found",
        )
    return CategoryRead.model_validate(category)


@router.put("/{category_id}", response_model=CategoryRead)
async def update_category(
    category_id: int,
    category_in: CategoryUpdate,
    db: DbDep,
    current_user: UserDep,
) -> CategoryRead:
    """
    Update a category.

    Args:
        category_id: Category ID
        category_in: Category update data
        db: Database session
        current_user: Current authenticated user

    Returns:
        Updated category

    Raises:
        HTTPException: If category not found or name already exists
    """
    category = await crud_category.get(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found",
        )
    try:
        category = await crud_category.update(db, category, category_in)
        return CategoryRead.model_validate(category)
    except ValueError as e:
        # Handle duplicate name or validation errors from CRUD
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        ) from e
    except Exception as e:
        # Handle other unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update category: {str(e)}",
        ) from e


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    db: DbDep,
    current_user: UserDep,
) -> None:
    """
    Delete a category.

    Args:
        category_id: Category ID
        db: Database session
        current_user: Current authenticated user

    Raises:
        HTTPException: If category not found or has associated expenses
    """
    category = await crud_category.get(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found",
        )
    try:
        await crud_category.delete(db, category)
    except CategoryHasExpensesException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        # Handle unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete category: {str(e)}",
        ) from e
