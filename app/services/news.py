from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor
import json
import logging
from pathlib import Path

import certifi
import feedparser
import requests


BASE_DIR = Path(__file__).resolve().parents[2]
SOURCES_PATH = BASE_DIR / "config" / "sources.json"

logger = logging.getLogger(__name__)


def load_sources():
    """Load enabled news sources from JSON."""

    with SOURCES_PATH.open(encoding="utf-8") as file:
        data = json.load(file)

    return [
        source
        for source in data["sources"]
        if source["enabled"]
    ]


def fetch_news(source, limit=5):
    """Fetch news from an RSS source."""

    try:
        response = requests.get(
            source["url"],
            timeout=15,
            verify=certifi.where(),
            headers={"User-Agent": "DailyDigest/0.1"}
        )

        response.raise_for_status()

        feed = feedparser.parse(response.content)

    except requests.RequestException as error:
        logger.error(
            "Failed to load %s: %s",
            source["name"],
            error
        )
        return []

    articles = []

    for entry in feed.entries[:limit]:
        article = {
            "title": entry.get("title", ""),
            "url": entry.get("link", ""),
            "published": entry.get("published"),
            "source": source["name"],
            "category": source["category"]
        }

        articles.append(article)

    return articles

def publication_timestamp(article: dict) -> float:
    """Convert publication date to a sortable timestamp."""

    published = article.get("published")

    if not published:
        return 0.0

    try:
        date = parsedate_to_datetime(published)

    except (TypeError, ValueError):
        try:
            date = datetime.fromisoformat(
                published.replace("Z", "+00:00")
            )
        except ValueError:
            return 0.0

    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)

    return date.timestamp()


def collect_news() -> list[dict]:
    """Collect news from multiple sources concurrently."""

    sources = load_sources()

    if not sources:
        return []

    articles = []

    with ThreadPoolExecutor(max_workers=5) as executor:
        results = executor.map(fetch_news, sources)

        for source_articles in results:
            articles.extend(source_articles)

    return sorted(
        articles,
        key=publication_timestamp,
        reverse=True
    )
