"""Script to update user passwords from placeholder to actual bcrypt hashes.

This script updates users that have 'hashed_password_placeholder' with proper bcrypt hashes.
Run this after setting up the database with sample data.

Usage:
    # Update all users with default password (admin123)
    uv run python -m src.scripts.update_user_passwords
    
    # Or with custom password via command line argument
    uv run python -m src.scripts.update_user_passwords --password "mycustompass"
    
    # Or with custom password via environment variable
    DEFAULT_PASSWORD=mycustompass uv run python -m src.scripts.update_user_passwords
    
    # Or interactive mode (will prompt for password)
    uv run python -m src.scripts.update_user_passwords --interactive
"""
import argparse
import asyncio
import getpass
import logging
import os

from sqlalchemy import select, update

from ..app.core.db.database import AsyncSession, local_session
from ..app.core.security import get_password_hash
from ..app.models.user import User

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Default password for users with placeholder hashes
DEFAULT_PASSWORD = "admin123"


async def update_user_passwords(session: AsyncSession, password: str) -> None:
    """Update passwords for users with placeholder hashes.
    
    Args:
        session: Database session
        password: Password to set for users
    """
    try:
        # Find all users with placeholder password
        query = select(User).where(User.hashed_password == "hashed_password_placeholder")
        result = await session.execute(query)
        users = result.scalars().all()

        if not users:
            logger.info("No users with placeholder passwords found.")
            return

        logger.info(f"Found {len(users)} user(s) with placeholder passwords.")
        logger.info("=" * 60)
        logger.info(f"Setting password for all users to: {password}")
        logger.info("=" * 60)

        for user in users:
            new_hash = get_password_hash(password)
            stmt = update(User).where(User.id == user.id).values(hashed_password=new_hash)
            await session.execute(stmt)
            logger.info(f"✓ Updated password for user: {user.username} (id: {user.id}, email: {user.email})")

        await session.commit()
        logger.info("=" * 60)
        logger.info("✓ All user passwords updated successfully!")
        logger.info("=" * 60)
        logger.info("You can now login with:")
        for user in users:
            logger.info(f"  - Username: {user.username} | Password: {password}")

    except Exception as e:
        await session.rollback()
        logger.error(f"Error updating user passwords: {e}")
        raise


def get_password_from_user(interactive: bool = False) -> str:
    """Get password from various sources.
    
    Priority:
    1. Command line argument (--password)
    2. Environment variable (DEFAULT_PASSWORD)
    3. Interactive prompt (--interactive)
    4. Default password
    
    Args:
        interactive: Whether to prompt for password interactively
        
    Returns:
        Password string to use
    """
    parser = argparse.ArgumentParser(
        description="Update user passwords from placeholder to bcrypt hashes"
    )
    parser.add_argument(
        "--password",
        "-p",
        type=str,
        help="Password to set for all users with placeholder passwords",
    )
    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Prompt for password interactively (more secure)",
    )
    
    args = parser.parse_args()
    
    # Priority 1: Command line argument
    if args.password:
        return args.password
    
    # Priority 2: Environment variable
    env_password = os.getenv("DEFAULT_PASSWORD")
    if env_password:
        return env_password
    
    # Priority 3: Interactive prompt
    if args.interactive or interactive:
        password = getpass.getpass("Enter password for users: ")
        password_confirm = getpass.getpass("Confirm password: ")
        if password != password_confirm:
            logger.error("Passwords do not match!")
            raise ValueError("Passwords do not match")
        if not password:
            logger.error("Password cannot be empty!")
            raise ValueError("Password cannot be empty")
        return password
    
    # Priority 4: Default password
    logger.warning(f"No password specified. Using default password: {DEFAULT_PASSWORD}")
    logger.warning("To set a custom password, use: --password 'your_password' or --interactive")
    return DEFAULT_PASSWORD


async def main():
    password = get_password_from_user()
    async with local_session() as session:
        await update_user_passwords(session, password=password)


if __name__ == "__main__":
    asyncio.run(main())

