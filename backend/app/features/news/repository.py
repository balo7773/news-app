# This file contains the repository for the News model.
# It handles all database operations related to news articles.
from datetime import datetime
from sqlalchemy import delete, desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.repository import BaseRepository
from app.models import News
from app.schemas import NewsCreate


class NewsRepository(BaseRepository[News, NewsCreate]):
    async def get_by_link(self, db: AsyncSession, *, link: str) -> News | None:
        """
        Fetch a single news item by its unique link.
        This is crucial for the polling service to avoid duplicates.
        """
        statement = select(self.model).where(self.model.link == link)
        result = await db.execute(statement)
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        category_id: int | None = None,
        source_id: int | None = None,
    ) -> list[News]:
        """Fetch a list of news items with pagination, eagerly loading relationships."""
        statement = (
            select(self.model)
            .options(
                selectinload(self.model.source), selectinload(self.model.category)
            )
        )
        if category_id:
            statement = statement.where(self.model.category_id == category_id)
        if source_id:
            statement = statement.where(self.model.source_id == source_id)

        statement = statement.order_by(desc(self.model.published_at)).offset(skip).limit(limit)
        result = await db.execute(statement)
        return list(result.scalars().all())

    async def search(
        self,
        db: AsyncSession,
        *,
        query: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[News]:
        """Search for news items by a query string in title or snippet."""
        search_query = f"%{query}%"
        statement = (
            select(self.model)
            .where(
                or_(
                    self.model.title.ilike(search_query),
                    self.model.snippet.ilike(search_query),
                )
            )
            .options(
                selectinload(self.model.source), selectinload(self.model.category)
            )
            .order_by(desc(self.model.published_at))
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(statement)
        return list(result.scalars().all())

    async def delete_old_news(self, db: AsyncSession, *, before_date: datetime) -> int:
        """Delete news items published before a given date and return the count."""
        statement = delete(self.model).where(self.model.published_at < before_date)
        result = await db.execute(statement)
        await db.commit()
        return result.rowcount


# Create a single instance of the repository for dependency injection
news_repository = NewsRepository(News)