from collections import defaultdict

from app.database.repository import (
    get_article,
    save_article,
    is_delivered
)
from app.services.news import collect_news
from app.services.translator import translate_text


def prepare_news(
    category: str | None = None,
    language: str = "en",
    limit: int = 5,
    chat_id: str | None = None
) -> list[dict]:
    """Collect, filter, translate and store news."""

    articles = collect_news()

    result = []
    seen_urls = set()
    category_counts = defaultdict(int)

    for article in articles:
        url = article["url"]
        article_category = article["category"]

        if category and article_category != category:
            continue

        if not url or url in seen_urls:
            continue

        if chat_id and is_delivered(url, chat_id):
            continue

        if category_counts[article_category] >= limit:
            continue

        seen_urls.add(url)
        category_counts[article_category] += 1

        stored_article = get_article(url)

        if language == "ru":
            if (
                stored_article
                and stored_article.get("translated_title")
            ):
                article["translated_title"] = stored_article[
                    "translated_title"
                ]
            else:
                translated = translate_text(
                    article["title"],
                    language
                )

                if translated != article["title"]:
                    article["translated_title"] = translated

        elif language != "en":
            translated = translate_text(
                article["title"],
                language
            )

            if translated != article["title"]:
                article["translated_title"] = translated

        if language == "ru":
            save_article(article)
        else:
            save_article({
                **article,
                "translated_title": None
            })

        result.append(article)

    return result
