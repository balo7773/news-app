# This file defines the generic BaseRepository class.
# It provides common, reusable database operations (CRUD) for all models.
from typing import Generic, Type, TypeVar

from pydantic import BaseModel, HttpUrl
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)


class BaseRepository(Generic[ModelType, CreateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        """
        Base class for data access layer.

        :param model: SQLAlchemy model class
        """
        self.model = model

    async def get(self, db: AsyncSession, id: int) -> ModelType | None:
        """Fetch a single record by its ID."""
        return await db.get(self.model, id)

    async def create(self, db: AsyncSession, *, obj_in: CreateSchemaType) -> ModelType:
        """Create a new record."""
        # Use .model_dump() to get a dictionary, which keeps datetime objects as is.
        obj_in_data = obj_in.model_dump()

        # Manually convert any specific Pydantic types to database-friendly types.
        # In this case, we convert HttpUrl to a plain string.
        for key, value in obj_in_data.items():
            if isinstance(value, HttpUrl):
                obj_in_data[key] = str(value)

        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj