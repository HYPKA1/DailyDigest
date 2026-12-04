from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.db import init_db
from app.models import Article
from app.services.digest import prepare_news


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="DailyDigest API",
    description="News aggregation and automation service",
    version="0.3.0",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {
        "name": "DailyDigest",
        "version": "0.3.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/news", response_model=list[Article])
def get_news(
    category: str | None = None,
    language: str = "en"
):
    return prepare_news(
        category=category,
        language=language
    )
