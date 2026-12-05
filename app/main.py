from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.db import init_db
from app.database.repository import (
    is_delivered,
    mark_delivered
)
from app.models import Article, DeliveryRequest
from app.services.digest import prepare_news
from app.database.users import get_or_create_user
from app.models import UserSettings


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="DailyDigest API",
    description="News aggregation and automation service",
    version="0.4.0",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {
        "name": "DailyDigest",
        "version": "0.4.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/news", response_model=list[Article])
def get_news(
    category: str | None = None,
    language: str = "en",
    chat_id: str | None = None
):
    articles = prepare_news(
        category=category,
        language=language
    )

    if chat_id:
        articles = [
            article
            for article in articles
            if not is_delivered(
                article["url"],
                chat_id
            )
        ]

    return articles


@app.post("/deliveries")
def create_delivery(delivery: DeliveryRequest):
    mark_delivered(
        urls=delivery.urls,
        chat_id=delivery.chat_id
    )

    return {
        "status": "ok",
        "processed": len(delivery.urls)
    }

@app.get("/users/{chat_id}", response_model=UserSettings)
def get_user(chat_id: str):
    return get_or_create_user(chat_id)
