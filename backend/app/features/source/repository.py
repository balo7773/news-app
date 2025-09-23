# This file contains the repository for the Source model.
# It handles all database operations related to news sources.
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import BaseRepository
from app.models import Source
from app.schemas import SourceCreate


class SourceRepository(BaseRepository[Source, SourceCreate]):
    async def list_all(self, db: AsyncSession) -> list[Source]:
        """Fetch all source records for the polling service."""
        statement = select(self.model)
        result = await db.execute(statement)
        return list(result.scalars().all())

    async def get_by_name(self, db: AsyncSession, *, name: str) -> Source | None:
        """Fetch a source by its name."""
        statement = select(self.model).where(self.model.name == name)
        result = await db.execute(statement)
        return result.scalar_one_or_none()


source_repository = SourceRepository(Source)