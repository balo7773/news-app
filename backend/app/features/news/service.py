# This file contains the service layer for the news feature.
# It orchestrates the repositories to perform business logic, like polling RSS feeds.
import asyncio
import re
import time
from datetime import datetime, timedelta

import feedparser
import httpx
from bs4 import BeautifulSoup
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import AsyncSessionLocal
from app.models import News, Source
from .repository import NewsRepository, news_repository
from app.features.category.repository import (
    CategoryRepository,
    category_repository,
)
from app.features.user_alert.repository import (
    UserAlertRepository,
    user_alert_repository,
)
from app.features.source.repository import SourceRepository, source_repository
from app.schemas import NewsCreate

# --- Headers to mimic a browser, preventing 403 Forbidden errors ---
HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "en-US,en;q=0.9",
    "Cache-Control": "max-age=0",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
}


class NewsService:
    def __init__(
        self,
        news_repo: NewsRepository = news_repository,
        source_repo: SourceRepository = source_repository,
        category_repo: CategoryRepository = category_repository,
        alert_repo: UserAlertRepository = user_alert_repository,
    ):
        self.news_repo = news_repo
        self.source_repo = source_repo
        self.category_repo = category_repo
        self.alert_repo = alert_repo

    def _clean_snippet(self, raw_html: str) -> str:
        """
        Parses HTML content from a summary, cleans it, and returns plain text.
        This is a private helper method for the service.
        """
        soup = BeautifulSoup(raw_html, "html.parser")
        text = soup.get_text(separator=" ").strip()
        text = text.replace("\xa0", " ")
        text = re.sub(r"The post .* appeared first on .*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"read more.*", "", text, flags=re.IGNORECASE)
        return re.sub(r"\s+", " ", text).strip()

    async def _trigger_alerts_for_news(self, *, news_item_id: int):
        """
        Asynchronously find and process alerts for a newly saved news item.
        This function creates its own database session to run independently.
        """
        async with AsyncSessionLocal() as db:
            news_item = await self.news_repo.get(db, id=news_item_id)
            if not news_item:
                print(f"Could not find news item with ID {news_item_id} for alert trigger.")
                return

            print(f"Checking for alerts for news: {news_item.title[:30]}...")
            matching_alerts = await self.alert_repo.get_alerts_for_news(
                db, source_id=news_item.source_id, category_id=news_item.category_id
            )
            if matching_alerts:
                print(
                    f"Found {len(matching_alerts)} alerts. "
                    "Dispatching notifications (simulation)..."
                )
                # In a real application, you would dispatch email jobs here.

    async def process_feeds(self, db: AsyncSession):
        """
        Main function to orchestrate the fetching, parsing, and saving of news.
        """
        sources = await self.source_repo.list_all(db)
        tasks = [self.process_single_feed(db, source) for source in sources]
        await asyncio.gather(*tasks)

    async def process_single_feed(self, db: AsyncSession, source: Source):
        """
        Processes a single RSS feed.
        """
        print(f"Processing feed: {source.name}")
        source_name = source.name  # Store the name before the session state changes
        try:
            # Fetch the feed content using httpx with browser-like headers
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    source.url, headers=HEADERS, follow_redirects=True, timeout=15.0
                )
                response.raise_for_status()

            # Parse the raw text with feedparser
            feed = feedparser.parse(response.text)

            if not feed.entries:
                print(f"No entries found for {source.name}")
                return

            print(f"Found {len(feed.entries)} entries for {source.name}. Checking for new items...")
            new_items_saved = 0

            # Loop through entries, which are usually sorted newest to oldest
            for entry in feed.entries:
                link = entry.get("link")
                if not link:
                    continue  # Skip entries without a link

                # Efficiency check: if this article link already exists, stop processing this feed
                existing_news = await self.news_repo.get_by_link(db, link=link)
                if existing_news:
                    break  # Found an old item, so the rest are also old

                # --- Extract and clean data from the feed entry ---
                title = entry.get("title", "No Title")
                raw_html_snippet = entry.get("summary", "")
                cleaned_snippet = self._clean_snippet(raw_html_snippet)
                published_struct = entry.get("published_parsed")
                published_dt = (
                    datetime.fromtimestamp(time.mktime(published_struct))
                    if published_struct
                    else datetime.utcnow()
                )

                # --- Resolve Category: get from feed or use a default ---
                category_name = "General"
                if entry.get("tags") and entry.tags[0].get("term"):
                    category_name = entry.tags[0].term
                category = await self.category_repo.get_or_create_by_name(db, name=category_name)

                # --- Create and save the new news item using the repository ---
                news_to_create = NewsCreate(title=title, link=link, snippet=cleaned_snippet, published_at=published_dt, source_id=source.id, category_id=category.id)
                
                # Log the article details before saving for better visibility
                print(f"  [+] Saving article: '{title}' from source: '{source.name}'")
                
                new_news_item = await self.news_repo.create(db, obj_in=news_to_create)
                new_items_saved += 1

                # --- Asynchronously trigger alerts for the new item ---
                # We use asyncio.create_task to run this concurrently without blocking the polling loop.
                asyncio.create_task(
                    self._trigger_alerts_for_news(news_item_id=new_news_item.id)
                )

            if new_items_saved > 0:
                await db.commit()  # Commit all new items for this feed in a single transaction.
                print(f"Saved {new_items_saved} new items from {source_name}.")

        except httpx.HTTPStatusError as e:
            print(f"Error fetching feed {source_name}: {e}")
        except Exception as e:
            print(f"An unexpected error occurred for feed {source_name}: {e}")

    async def list_news(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        category_id: int | None = None,
        source_id: int | None = None,
    ) -> list[News]:
        """List news articles by calling the repository."""
        return await self.news_repo.get_multi(
            db, skip=skip, limit=limit, category_id=category_id, source_id=source_id
        )

    async def search_news(
        self,
        db: AsyncSession,
        *,
        query: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[News]:
        """Search news articles by calling the repository."""
        return await self.news_repo.search(db, query=query, skip=skip, limit=limit)

    async def cleanup_old_news(self, db: AsyncSession):
        """Deletes news items older than the configured retention period."""
        retention_delta = timedelta(days=settings.NEWS_RETENTION_DAYS)
        cutoff_date = datetime.utcnow() - retention_delta
        deleted_count = await self.news_repo.delete_old_news(db, before_date=cutoff_date)
        if deleted_count > 0:
            print(f"Cleaned up and deleted {deleted_count} old news articles.")


news_service = NewsService()