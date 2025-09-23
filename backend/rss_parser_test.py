import asyncio
import time
from pprint import pprint
from datetime import datetime
import re

import feedparser
import httpx
from bs4 import BeautifulSoup

# --- Your RSS Feeds ---
# Add the RSS feed URLs you want to test here.
RSS_FEEDS_TO_TEST = [
    "https://nairametrics.com/feed/",
    "https://businessday.ng/feed/",
    "https://www.thisdaylive.com/category/business/feed/",
    "https://www.globalviewng.com/feed/"
]

# --- Headers to mimic a browser ---
HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "en-US,en;q=0.9",
    "Cache-Control": "max-age=0",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
}

def clean_snippet(raw_html: str) -> str:
    """
    Parses HTML content, cleans it, and returns plain text.
    """
    # 1. Use BeautifulSoup to get the initial text
    soup = BeautifulSoup(raw_html, "html.parser")
    text = soup.get_text(separator=" ").strip()

    # 2. Normalize whitespace and remove HTML entities like &nbsp;
    text = text.replace("\xa0", " ")

    # 3. Remove common boilerplate text patterns
    # Pattern for "The post ... appeared first on ..."
    text = re.sub(r"The post .* appeared first on .*", "", text, flags=re.IGNORECASE)
    # Pattern for "read more ..."
    text = re.sub(r"read more.*", "", text, flags=re.IGNORECASE)

    # 4. Collapse multiple spaces into one and strip leading/trailing whitespace
    return re.sub(r"\s+", " ", text).strip()

async def test_parse_feeds():
    """
    Fetches and parses a list of RSS feeds for testing purposes.
    """
    if not RSS_FEEDS_TO_TEST:
        print("Please add at least one URL to the RSS_FEEDS_TO_TEST list.")
        return

    async with httpx.AsyncClient() as client:
        for url in RSS_FEEDS_TO_TEST:
            print(f"\n{'='*20} Fetching Feed: {url} {'='*20}")
            try:
                response = await client.get(
                    url, headers=HEADERS, follow_redirects=True, timeout=15.0
                )
                response.raise_for_status()

                feed = feedparser.parse(response.text)

                print(f"Found {len(feed.entries)} entries.")

                # Let's inspect the first entry to understand its structure
                if feed.entries:
                    print("\n--- First Entry Raw Data ---")
                    pprint(feed.entries[0])

                    print("\n--- Parsed & Cleaned Data ---")
                    entry = feed.entries[0]

                    # 1. Get title and link
                    title = entry.get("title")
                    link = entry.get("link")

                    # 2. Parse and clean the snippet from HTML
                    raw_html_snippet = entry.get("summary", "")
                    cleaned_snippet = clean_snippet(raw_html_snippet)

                    # 3. Convert the published date
                    published_struct = entry.get("published_parsed")
                    published_dt = (
                        datetime.fromtimestamp(time.mktime(published_struct))
                        if published_struct
                        else datetime.utcnow()
                    )

                    pprint({"title": title, "link": link, "snippet": cleaned_snippet, "published_at": published_dt})
            except httpx.HTTPStatusError as e:
                print(f"HTTP Error fetching feed: {e}")
            except Exception as e:
                print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    asyncio.run(test_parse_feeds())