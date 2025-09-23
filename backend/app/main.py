from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.core.config import settings
from app.db.session import AsyncSessionLocal
from app.api import alert as alert_api
from app.api import auth as auth_api
from app.api import category as category_api
from app.api import source as source_api
from app.api import news as news_api
from app.web import routes as web_routes
from app.features.news.service import news_service

# Initialize the scheduler
scheduler = AsyncIOScheduler()

# Create the main FastAPI application instance
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
)

# --- Mount Static Files and Configure Templates ---
BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


# --- Include API Routers ---
app.include_router(news_api.router, prefix="/api/v1/news", tags=["News"])
app.include_router(category_api.router, prefix="/api/v1/categories", tags=["Categories"])
app.include_router(auth_api.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(alert_api.router, prefix="/api/v1/alerts", tags=["Alerts"])
app.include_router(source_api.router, prefix="/api/v1/sources", tags=["Sources"])
app.include_router(web_routes.router)


async def poll_news_feeds_job():
    """
    A wrapper function for the news polling service.
    It creates a new database session for the background job.
    """
    print("Scheduler starting job: poll_news_feeds_job")
    async with AsyncSessionLocal() as db:
        await news_service.process_feeds(db)
    print("Scheduler finished job: poll_news_feeds_job")


async def cleanup_old_news_job():
    """
    A wrapper function for the news cleanup service.
    """
    print("Scheduler starting job: cleanup_old_news_job")
    async with AsyncSessionLocal() as db:
        await news_service.cleanup_old_news(db)
    print("Scheduler finished job: cleanup_old_news_job")


@app.on_event("startup")
async def startup_event():
    """
    Actions to take on application startup.
    - Add and start the background scheduler job.
    """
    scheduler.add_job(
        poll_news_feeds_job,
        "interval",
        minutes=settings.POLLING_INTERVAL_MINUTES,
        # Defer the first run to 10 seconds after startup to avoid blocking.
        next_run_time=datetime.now(timezone.utc) + timedelta(seconds=10),
    )
    # Add the cleanup job to run once every day
    scheduler.add_job(cleanup_old_news_job, "interval", days=1)

    scheduler.start()
    print("Scheduler has been started.")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Actions to take on application shutdown.
    - Gracefully stop the scheduler.
    """
    scheduler.shutdown()
    print("Scheduler has been shut down.")
