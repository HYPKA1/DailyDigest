from pydantic import BaseModel


class Article(BaseModel):
    title: str
    url: str
    published: str | None = None
    source: str
    category: str
