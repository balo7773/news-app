# This file defines the API routes for the source feature.
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.features.source.repository import source_repository
from app.models import Source
from app.schemas import SourceRead

router = APIRouter()


@router.get("", response_model=list[SourceRead])
async def read_sources(
    db: AsyncSession = Depends(get_db),
) -> list[Source]:
    """
    Retrieve a list of all available news sources.
    """
    sources = await source_repository.list_all(db)
    return sources