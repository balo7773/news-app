# This file contains the service layer for authentication-related business logic.
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.features.user.repository import UserRepository, user_repository
from app.models import User
from app.schemas import UserCreate


class AuthService:
    def __init__(self, user_repo: UserRepository = user_repository):
        self.user_repo = user_repo

    async def register_user(self, db: AsyncSession, *, user_in: UserCreate) -> User:
        """Register a new user after validating the input."""
        existing_user = await self.user_repo.get_by_email(db, email=user_in.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A user with this email already exists.",
            )

        # Create the User model instance directly with the hashed password
        hashed_password = get_password_hash(user_in.password)
        db_user = User(email=user_in.email, password_hash=hashed_password)
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
        return db_user

    async def authenticate_user(self, db: AsyncSession, *, email: str, password: str) -> User | None:
        """Authenticate a user by email and password."""
        user = await self.user_repo.get_by_email(db, email=email)
        if not user or not verify_password(password, user.password_hash):
            return None
        return user


auth_service = AuthService()