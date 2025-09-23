# This file defines the API routes for the news feature.
# It follows the controller pattern, handling HTTP requests and responses.
import json

import redis.asyncio as aioredis
from fastapi import APIRouter, Depends, Query
from fastapi.encoders import jsonable_encoder
from pydantic import parse_obj_as
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.redis import get_redis_client
from app.db.session import get_db
from app.features.news.service import news_service
from app.models import News
from app.schemas import NewsRead

router = APIRouter()


@router.get("", response_model=list[NewsRead])
async def read_news(
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis_client),
    skip: int = Query(0, description="Number of records to skip for pagination", ge=0),
    limit: int = Query(
        100, description="Maximum number of records to return", ge=1, le=200
    ),
    category_id: int
    | None = Query(None, description="Filter news by a specific category ID"),
    source_id: int
    | None = Query(None, description="Filter news by a specific source ID"),
) -> list[News]:
    """
    Retrieve a list of news articles with pagination and optional filters.
    Uses a cache to improve performance.
    """
    # 1. Create a unique cache key for this specific request
    cache_key = f"news:skip={skip}:limit={limit}:cat={category_id}:src={source_id}"

    # 2. Try to fetch the result from the cache
    cached_news = await redis.get(cache_key)

    if cached_news:
        # Cache hit
        print(f"Cache HIT for key: {cache_key}")
        loaded_data = json.loads(cached_news)
        return parse_obj_as(list[NewsRead], loaded_data)

    # 3. Cache miss: Fetch from the database
    print(f"Cache MISS for key: {cache_key}")
    news_items = await news_service.list_news(
        db,
        skip=skip,
        limit=limit,
        category_id=category_id,
        source_id=source_id,
    )

    # 4. Store the result in the cache for next time
    await redis.set(
        cache_key, json.dumps(jsonable_encoder(news_items)), ex=settings.CACHE_TTL_SECONDS
    )

    return news_items


@router.get("/search", response_model=list[NewsRead])
async def search_news(
    q: str,
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> list[News]:
    """
    Search for news articles by a query string.
    Note: This endpoint is not cached as search queries are highly variable.
    """
    if not q.strip():
        return []

    news_items = await news_service.search_news(db, query=q, skip=skip, limit=limit)
    return news_items