"""
Script to reset password for a specific user.

Usage:
    # Reset password for user "sang" with password "123456"
    uv run python -m src.scripts.reset_user_password --username sang --password 123456
    
    # Interactive mode (will prompt for username and password)
    uv run python -m src.scripts.reset_user_password --interactive
    
    # Reset password via email
    uv run python -m src.scripts.reset_user_password --email sang@example.com --password 123456
"""

import argparse
import asyncio
import getpass
import logging
import os

from sqlalchemy import select, update

from ..app.core.db.database import local_session
from ..app.core.security import get_password_hash
from ..app.models.user import User

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def reset_user_password(
    session, username: str = None, email: str = None, password: str = None
) -> None:
    """Reset password for a specific user.
    
    Args:
        session: Database session
        username: Username to find user
        email: Email to find user (alternative to username)
        password: New password to set
    """
    try:
        # Find user by username or email
        if username:
            query = select(User).where(User.username == username)
        elif email:
            query = select(User).where(User.email == email)
        else:
            logger.error("Either username or email must be provided")
            return
        
        result = await session.execute(query)
        user = result.scalar_one_or_none()
        
        if not user:
            logger.error(f"User not found: username={username}, email={email}")
            return
        
        # Hash the new password
        new_hash = get_password_hash(password)
        
        # Update password
        stmt = update(User).where(User.id == user.id).values(hashed_password=new_hash)
        await session.execute(stmt)
        await session.commit()
        
        logger.info("=" * 60)
        logger.info("✅ Password reset successfully!")
        logger.info("=" * 60)
        logger.info(f"User: {user.username} (id: {user.id})")
        logger.info(f"Email: {user.email}")
        logger.info(f"New password: {password}")
        logger.info("=" * 60)
        logger.info("You can now login with:")
        logger.info(f"  Username: {user.username}")
        logger.info(f"  Password: {password}")
        
    except Exception as e:
        await session.rollback()
        logger.error(f"Error resetting password: {e}")
        import traceback
        traceback.print_exc()
        raise


def get_credentials_from_user(interactive: bool = False) -> tuple[str | None, str | None, str]:
    """Get username/email and password from various sources.
    
    Args:
        interactive: Whether to prompt interactively
        
    Returns:
        Tuple of (username, email, password)
    """
    parser = argparse.ArgumentParser(
        description="Reset password for a specific user"
    )
    parser.add_argument(
        "--username",
        "-u",
        type=str,
        help="Username of the user to reset password",
    )
    parser.add_argument(
        "--email",
        "-e",
        type=str,
        help="Email of the user to reset password",
    )
    parser.add_argument(
        "--password",
        "-p",
        type=str,
        help="New password to set",
    )
    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Prompt for username/email and password interactively",
    )
    
    args = parser.parse_args()
    
    username = None
    email = None
    password = None
    
    if args.interactive or interactive:
        # Interactive mode
        print("\n=== Reset User Password ===")
        identifier = input("Enter username or email: ").strip()
        if "@" in identifier:
            email = identifier
        else:
            username = identifier
        
        password = getpass.getpass("Enter new password: ")
        password_confirm = getpass.getpass("Confirm new password: ")
        
        if password != password_confirm:
            logger.error("Passwords do not match!")
            raise ValueError("Passwords do not match")
        
        if not password:
            logger.error("Password cannot be empty!")
            raise ValueError("Password cannot be empty")
    else:
        # Command line arguments
        username = args.username
        email = args.email
        password = args.password
        
        if not username and not email:
            logger.error("Either --username or --email must be provided")
            raise ValueError("Either username or email must be provided")
        
        if not password:
            logger.error("--password must be provided")
            raise ValueError("Password must be provided")
    
    return username, email, password


async def main():
    try:
        username, email, password = get_credentials_from_user()
        
        async with local_session() as session:
            await reset_user_password(
                session,
                username=username,
                email=email,
                password=password
            )
    except Exception as e:
        logger.error(f"Failed to reset password: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)

