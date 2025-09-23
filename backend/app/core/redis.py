# This file manages the Redis connection and provides a client for caching.
import redis.asyncio as aioredis

from .config import settings

# Create a Redis connection pool. This is more efficient than creating a new
# connection for every request.
redis_pool = aioredis.ConnectionPool.from_url(
    f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/0",
    decode_responses=True,  # Decode responses from bytes to strings
)


async def get_redis_client():
    """
    Dependency to get a Redis client from the connection pool.
    Ensures the connection is properly closed.
    """
    client = aioredis.Redis(connection_pool=redis_pool)
    try:
        yield client
    finally:
        await client.close()