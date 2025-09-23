# This file contains the repository for the Category model.
# It inherits generic CRUD operations from the BaseRepository.
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.repository import BaseRepository
from app.models import Category
from app.schemas import CategoryCreate


class CategoryRepository(BaseRepository[Category, CategoryCreate]):
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Category | None:
        """Fetch a category by its name."""
        statement = select(self.model).where(self.model.name == name)
        result = await db.execute(statement)
        return result.scalar_one_or_none()

    async def get_or_create_by_name(self, db: AsyncSession, *, name: str) -> Category:
        """Fetch a category by name, or create it if it doesn't exist."""
        category = await self.get_by_name(db, name=name)
        if category:
            return category

        # Category does not exist, create it
        new_category_schema = CategoryCreate(name=name)
        return await self.create(db, obj_in=new_category_schema)

    async def list_all(self, db: AsyncSession) -> list[Category]:
        """Fetch all category records."""
        statement = select(self.model).order_by(self.model.name)
        result = await db.execute(statement)
        return list(result.scalars().all())


category_repository = CategoryRepository(Category)