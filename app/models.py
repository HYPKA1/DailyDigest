from pydantic import BaseModel


class Article(BaseModel):
    title: str
    translated_title: str | None = None
    url: str
    published: str | None = None
    source: str
    category: str
