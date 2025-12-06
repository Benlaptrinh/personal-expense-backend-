from typing import Annotated, Any, cast

from fastapi import APIRouter, Depends, Request
from fastcrud.paginated import PaginatedListResponse, compute_offset, paginated_response
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func

from ...api.dependencies import get_current_superuser, get_current_user
from ...core.db.database import async_get_db, local_session
from ...core.exceptions.http_exceptions import DuplicateValueException, ForbiddenException, NotFoundException
from ...core.logger import logging
from ...core.security import blacklist_token, get_password_hash, oauth2_scheme
from ...crud.crud_rate_limit import crud_rate_limits
from ...crud.crud_tier import crud_tiers
from ...crud.crud_users import crud_users
from ...models.user import User
from ...schemas.tier import TierRead
from ...schemas.user import UserCreate, UserCreateInternal, UserRead, UserTierUpdate, UserUpdate

logger = logging.getLogger(__name__)

router = APIRouter(tags=["users"])


@router.post("/user", response_model=UserRead, status_code=201)
async def write_user(
    request: Request, user: UserCreate, db: Annotated[AsyncSession, Depends(async_get_db)]
) -> UserRead:
    try:
        # Check for existing email using direct SQL query to ensure we check the correct table
        # This avoids any SQLAlchemy mapping issues
        logger.info(f"Checking for existing email: {user.email}")
        logger.info(f"Using table: {User.__tablename__} for User model")
        
        # Use raw SQL query to check directly in users_account table
        # This ensures we're checking the correct table regardless of any mapping issues
        async with local_session() as fresh_db:
            # Direct SQL query to users_account table
            raw_email_query = text("""
                SELECT id, username, email, full_name 
                FROM users_account 
                WHERE email = :email
            """)
            raw_email_result = await fresh_db.execute(raw_email_query, {"email": user.email})
            raw_email_user = raw_email_result.fetchone()
            
            # Also check with SQLAlchemy ORM for comparison
            orm_email_query = select(User).where(User.email == user.email)
            orm_email_result = await fresh_db.execute(orm_email_query)
            orm_email_user = orm_email_result.scalar_one_or_none()
            
            email_exists_committed = raw_email_user is not None
            
            logger.info(f"Email check results:")
            logger.info(f"  - Raw SQL query (users_account table): {raw_email_user}")
            logger.info(f"  - ORM query (User model): {orm_email_user}")
            logger.info(f"  - Email exists: {email_exists_committed}")
            
            # Only raise error if email exists in committed data
            if email_exists_committed:
                logger.warning(
                    f"Email {user.email} already exists in users_account table. "
                    f"Existing user: id={raw_email_user[0]}, username={raw_email_user[1]}, "
                    f"email={raw_email_user[2]}, name={raw_email_user[3]}"
                )
                raise DuplicateValueException("Email is already registered")

        # Check for existing username using direct SQL query
        logger.info(f"Checking for existing username: {user.username}")
        
        # Use raw SQL query to check directly in users_account table
        async with local_session() as fresh_db:
            # Direct SQL query to users_account table
            raw_username_query = text("""
                SELECT id, username, email, full_name 
                FROM users_account 
                WHERE username = :username
            """)
            raw_username_result = await fresh_db.execute(raw_username_query, {"username": user.username})
            raw_username_user = raw_username_result.fetchone()
            
            # Also check with SQLAlchemy ORM for comparison
            orm_username_query = select(User).where(User.username == user.username)
            orm_username_result = await fresh_db.execute(orm_username_query)
            orm_username_user = orm_username_result.scalar_one_or_none()
            
            username_exists_committed = raw_username_user is not None
            
            logger.info(f"Username check results:")
            logger.info(f"  - Raw SQL query (users_account table): {raw_username_user}")
            logger.info(f"  - ORM query (User model): {orm_username_user}")
            logger.info(f"  - Username exists: {username_exists_committed}")
            
            # Only raise error if username exists in committed data
            if username_exists_committed:
                logger.warning(
                    f"Username {user.username} already exists in users_account table. "
                    f"Existing user: id={raw_username_user[0]}, username={raw_username_user[1]}, "
                    f"email={raw_username_user[2]}, name={raw_username_user[3]}"
                )
                raise DuplicateValueException("Username not available")

        user_internal_dict = user.model_dump()
        user_internal_dict["hashed_password"] = get_password_hash(password=user_internal_dict["password"])
        del user_internal_dict["password"]

        user_internal = UserCreateInternal(**user_internal_dict)
        logger.info(f"Creating user with email: {user.email}, username: {user.username}")
        created_user = await crud_users.create(db=db, object=user_internal)
        logger.info(f"User created with ID: {created_user.id if hasattr(created_user, 'id') else created_user.get('id')}")
        
        # Commit the transaction to ensure data is saved to database
        await db.commit()
        logger.info("Transaction committed successfully")
        
        # Verify the user was actually saved by querying again
        verify_query = select(User).where(User.email == user.email)
        verify_result = await db.execute(verify_query)
        verified_user = verify_result.scalar_one_or_none()
        if verified_user:
            logger.info(f"Verified: User with email {user.email} exists in database with ID: {verified_user.id}")
        else:
            logger.error(f"ERROR: User with email {user.email} was NOT found in database after commit!")
        
        # Refresh the created user to get the latest data from database (only if it's an object, not dict)
        if not isinstance(created_user, dict):
            await db.refresh(created_user)

        # Create UserRead with default values for fields not in database
        # Since database doesn't have profile_image_url and tier_id, we set defaults
        # Handle both dict and object returns from crud
        if isinstance(created_user, dict):
            user_read_dict = {
                "id": created_user["id"],
                "name": created_user["name"],
                "username": created_user["username"],
                "email": created_user["email"],
                # profile_image_url and tier_id will use defaults from UserRead schema
            }
        else:
            user_read_dict = {
                "id": created_user.id,
                "name": created_user.name,
                "username": created_user.username,
                "email": created_user.email,
                # profile_image_url and tier_id will use defaults from UserRead schema
            }
        
        return UserRead(**user_read_dict)
    except Exception as e:
        # Rollback transaction on error
        await db.rollback()
        raise


@router.get("/users", response_model=PaginatedListResponse[UserRead])
async def read_users(
    request: Request, db: Annotated[AsyncSession, Depends(async_get_db)], page: int = 1, items_per_page: int = 10
) -> dict:
    users_data = await crud_users.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
        is_deleted=False,
    )

    response: dict[str, Any] = paginated_response(crud_data=users_data, page=page, items_per_page=items_per_page)
    return response


@router.get("/user/me/", response_model=UserRead)
async def read_users_me(request: Request, current_user: Annotated[dict, Depends(get_current_user)]) -> dict:
    return current_user


@router.get("/user/{username}", response_model=UserRead)
async def read_user(request: Request, username: str, db: Annotated[AsyncSession, Depends(async_get_db)]) -> UserRead:
    db_user = await crud_users.get(db=db, username=username, is_deleted=False, schema_to_select=UserRead)
    if db_user is None:
        raise NotFoundException("User not found")

    return cast(UserRead, db_user)



@router.patch("/user/{username}")
async def patch_user(
    request: Request,
    values: UserUpdate,
    username: str,
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> dict[str, str]:
    db_user = await crud_users.get(db=db, username=username)
    if db_user is None:
        raise NotFoundException("User not found")

    if isinstance(db_user, dict):
        db_username = db_user["username"]
        db_email = db_user["email"]
    else:
        db_username = db_user.username
        db_email = db_user.email

    if db_username != current_user["username"]:
        raise ForbiddenException()

    if values.email is not None and values.email != db_email:
        if await crud_users.exists(db=db, email=values.email):
            raise DuplicateValueException("Email is already registered")
 
    if values.username is not None and values.username != db_username:
        if await crud_users.exists(db=db, username=values.username):
            raise DuplicateValueException("Username not available")

    await crud_users.update(db=db, object=values, username=username)
    return {"message": "User updated"}


@router.delete("/user/{username}")
async def erase_user(
    request: Request,
    username: str,
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
    token: str = Depends(oauth2_scheme),
) -> dict[str, str]:
    db_user = await crud_users.get(db=db, username=username, schema_to_select=UserRead)
    if not db_user:
        raise NotFoundException("User not found")

    if username != current_user["username"]:
        raise ForbiddenException()

    await crud_users.delete(db=db, username=username)
    await blacklist_token(token=token, db=db)
    return {"message": "User deleted"}


@router.delete("/db_user/{username}", dependencies=[Depends(get_current_superuser)])
async def erase_db_user(
    request: Request,
    username: str,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    token: str = Depends(oauth2_scheme),
) -> dict[str, str]:
    db_user = await crud_users.exists(db=db, username=username)
    if not db_user:
        raise NotFoundException("User not found")

    await crud_users.db_delete(db=db, username=username)
    await blacklist_token(token=token, db=db)
    return {"message": "User deleted from the database"}


@router.get("/user/{username}/rate_limits", dependencies=[Depends(get_current_superuser)])
async def read_user_rate_limits(
    request: Request, username: str, db: Annotated[AsyncSession, Depends(async_get_db)]
) -> dict[str, Any]:
    db_user = await crud_users.get(db=db, username=username, schema_to_select=UserRead)
    if db_user is None:
        raise NotFoundException("User not found")

    db_user = cast(UserRead, db_user)
    user_dict = db_user.model_dump()
    if db_user.tier_id is None:
        user_dict["tier_rate_limits"] = []
        return user_dict

    db_tier = await crud_tiers.get(db=db, id=db_user.tier_id, schema_to_select=TierRead)
    if db_tier is None:
        raise NotFoundException("Tier not found")

    db_tier = cast(TierRead, db_tier)
    db_rate_limits = await crud_rate_limits.get_multi(db=db, tier_id=db_tier.id)

    user_dict["tier_rate_limits"] = db_rate_limits["data"]

    return user_dict


@router.get("/user/{username}/tier")
async def read_user_tier(
    request: Request, username: str, db: Annotated[AsyncSession, Depends(async_get_db)]
) -> dict | None:
    db_user = await crud_users.get(db=db, username=username, schema_to_select=UserRead)
    if db_user is None:
        raise NotFoundException("User not found")

    db_user = cast(UserRead, db_user)
    if db_user.tier_id is None:
        return None

    db_tier = await crud_tiers.get(db=db, id=db_user.tier_id, schema_to_select=TierRead)
    if not db_tier:
        raise NotFoundException("Tier not found")

    db_tier = cast(TierRead, db_tier)

    user_dict = db_user.model_dump()
    tier_dict = db_tier.model_dump()

    for key, value in tier_dict.items():
        user_dict[f"tier_{key}"] = value

    return user_dict


@router.patch("/user/{username}/tier", dependencies=[Depends(get_current_superuser)])
async def patch_user_tier(
    request: Request, username: str, values: UserTierUpdate, db: Annotated[AsyncSession, Depends(async_get_db)]
) -> dict[str, str]:
    db_user = await crud_users.get(db=db, username=username, schema_to_select=UserRead)
    if db_user is None:
        raise NotFoundException("User not found")

    db_user = cast(UserRead, db_user)
    db_tier = await crud_tiers.get(db=db, id=values.tier_id, schema_to_select=TierRead)
    if db_tier is None:
        raise NotFoundException("Tier not found")

    await crud_users.update(db=db, object=values.model_dump(), username=username)
    return {"message": f"User {db_user.name} Tier updated"}


@router.get("/debug/users", tags=["debug"])
async def debug_list_users(
    db: Annotated[AsyncSession, Depends(async_get_db)]
) -> dict[str, Any]:
    """Debug endpoint to list all users directly from database."""
    try:
        # Query all users directly with current session
        query = select(User)
        result = await db.execute(query)
        users_current = result.scalars().all()
        
        users_list_current = []
        for user in users_current:
            users_list_current.append({
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "name": user.name,
                "created_at": str(user.created_at),
            })
        
        # Also query with fresh session to see only committed data
        users_list_committed = []
        async with local_session() as fresh_db:
            fresh_query = select(User)
            fresh_result = await fresh_db.execute(fresh_query)
            users_committed = fresh_result.scalars().all()
            
            for user in users_committed:
                users_list_committed.append({
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "name": user.name,
                    "created_at": str(user.created_at),
                })
        
        # Check for specific email
        email_to_check = "sang01@gmail.com"
        async with local_session() as fresh_db:
            email_check_query = select(User).where(User.email == email_to_check)
            email_check_result = await fresh_db.execute(email_check_query)
            email_user = email_check_result.scalar_one_or_none()
        
        # Also check with CRUD
        crud_users_data = await crud_users.get_multi(db=db, limit=100)
        
        return {
            "table_name": User.__tablename__,
            "database_info": {
                "current_session_count": len(users_list_current),
                "committed_data_count": len(users_list_committed),
            },
            "current_session_users": users_list_current,
            "committed_users": users_list_committed,
            "email_check": {
                "email": email_to_check,
                "exists": email_user is not None,
                "user_data": {
                    "id": email_user.id,
                    "username": email_user.username,
                    "email": email_user.email,
                    "name": email_user.name,
                } if email_user else None,
            },
            "crud_count": crud_users_data.get("total_count", 0),
            "crud_users": crud_users_data.get("data", []),
        }
    except Exception as e:
        logger.error(f"Error in debug endpoint: {e}")
        import traceback
        return {"error": str(e), "traceback": traceback.format_exc()}
