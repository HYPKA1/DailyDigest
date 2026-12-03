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


def collect_news():
    """Collect news from all enabled sources."""

    articles = []

    for source in load_sources():
        articles.extend(fetch_news(source))

    return articles
