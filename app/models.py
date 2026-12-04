from pydantic import BaseModel


class Article(BaseModel):
    title: str
    translated_title: str | None = None
    url: str
    published: str | None = None
    source: str
    category: str

class DeliveryRequest(BaseModel):
    chat_id: str
    urls: list[str]
