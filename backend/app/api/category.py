# This file defines the API routes for the category feature.
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.features.category.repository import category_repository
from app.models import Category
from app.schemas import CategoryRead

router = APIRouter()


@router.get("", response_model=list[CategoryRead])
async def read_categories(
    db: AsyncSession = Depends(get_db),
) -> list[Category]:
    """
    Retrieve a list of all available news categories.
    """
    categories = await category_repository.list_all(db)
    return categories