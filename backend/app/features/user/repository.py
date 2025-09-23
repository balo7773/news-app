# This file contains the repository for the User model.
# It handles all database operations related to users, such as fetching by email.
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import BaseRepository
from app.models import User
from app.schemas import UserCreate


class UserRepository(BaseRepository[User, UserCreate]):
    async def get_by_email(self, db: AsyncSession, *, email: str) -> User | None:
        """Fetch a single user by their email for authentication."""
        statement = select(self.model).where(self.model.email == email)
        result = await db.execute(statement)
        return result.scalar_one_or_none()


user_repository = UserRepository(User)