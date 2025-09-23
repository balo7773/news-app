# This script is used to seed the database with initial data, like news sources.
# It's designed to be run manually from the command line during development.
import asyncio

from app.db.session import AsyncSessionLocal
from app.features.source.repository import source_repository
from app.schemas import SourceCreate

# --- Define the initial list of RSS feeds here ---
INITIAL_SOURCES = [
    {"name": "Nairametrics", "url": "https://nairametrics.com/feed/"},
    {"name": "Business Day", "url": "https://businessday.ng/feed/"},
    {"name": "ThisDay Live (Business)", "url": "https://www.thisdaylive.com/category/business/feed/"},
    {"name": "GlobalView NG", "url": "https://www.globalviewng.com/feed/"},
]


async def seed_sources():
    """
    Adds the initial news sources to the database if they don't already exist.
    """
    print("Seeding initial news sources...")
    # Get a database session
    db = AsyncSessionLocal()
    try:
        for source_data in INITIAL_SOURCES:
            # Check if the source already exists by name
            existing_source = await source_repository.get_by_name(db, name=source_data["name"])
            if not existing_source:
                # If it doesn't exist, create it
                source_to_create = SourceCreate(name=source_data["name"], url=source_data["url"])
                await source_repository.create(db, obj_in=source_to_create)
                await db.commit()  # Commit the new source since create() no longer does.
                print(f"  - Created source: {source_data['name']}")
            else:
                print(f"  - Source '{source_data['name']}' already exists. Skipping.")
    finally:
        # Always close the session
        await db.close()
    print("Seeding complete.")


if __name__ == "__main__":
    asyncio.run(seed_sources())