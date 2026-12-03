from fastapi import FastAPI

from app.models import Article
from app.services.news import collect_news


app = FastAPI(
    title="DailyDigest API",
    description="News aggregation and automation service",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "name": "DailyDigest",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/news", response_model=list[Article])
def get_news(category: str | None = None):
    articles = collect_news()

    if category:
        articles = [
            article
            for article in articles
            if article["category"] == category
        ]

    return articles
