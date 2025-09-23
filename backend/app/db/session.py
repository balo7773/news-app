from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import settings

# The SQLAlchemy engine is the entry point to the database.
# We use an async engine for compatibility with FastAPI.
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,  # Set to False in production
)

# The sessionmaker provides a factory for creating new Session objects.
AsyncSessionLocal = async_sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)


async def get_db():
    """Dependency to get an async database session and ensure it's closed."""
    db = AsyncSessionLocal()
    try:
        yield db
    finally:
        await db.close()