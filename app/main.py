from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi import Query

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
    chat_id: str | None = None,
    limit: int = Query(default=5, ge=1, le=20)
):
    return prepare_news(
        category=category,
        language=language,
        limit=limit,
        chat_id=chat_id
    )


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
