# This file contains the repository for the UserAlert model.
# It handles all database operations related to user alerts.
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import BaseRepository
from app.models import UserAlert
from app.schemas import UserAlertCreate


class UserAlertRepository(BaseRepository[UserAlert, UserAlertCreate]):
    async def get_alerts_for_news(
        self, db: AsyncSession, *, source_id: int, category_id: int
    ) -> list[UserAlert]:
        """
        Fetch all user alerts that match a given source or category.
        """
        statement = select(self.model).where(
            or_(
                self.model.source_id == source_id,
                self.model.category_id == category_id,
            )
        )
        result = await db.execute(statement)
        return list(result.scalars().all())


user_alert_repository = UserAlertRepository(UserAlert)