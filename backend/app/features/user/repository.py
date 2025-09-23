# This file contains the repository for the User model.
# It handles all database operations related to users, such as fetching by email.
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.db.repository import BaseRepository
from app.models import User
from app.schemas import UserCreate


class UserRepository(BaseRepository[User, UserCreate]):
    async def get_by_email(self, db: AsyncSession, *, email: str) -> User | None:
        """Fetch a single user by their email for authentication."""
        statement = select(self.model).where(self.model.email == email)
        result = await db.execute(statement)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, *, obj_in: UserCreate) -> User:
        """
        Create a new user, hashing the password before storage.
        This overrides the base create method to handle password hashing.
        """
        # Create a dictionary with the correct fields for the User model
        create_data = {
            "email": obj_in.email,
            "password_hash": get_password_hash(obj_in.password),
        }
        db_obj = self.model(**create_data)
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj


user_repository = UserRepository(User)