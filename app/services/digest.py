from app.database.repository import get_article, save_article
from app.services.news import collect_news
from app.services.translator import translate_text


def prepare_news(
    category: str | None = None,
    language: str = "en"
) -> list[dict]:
    """Collect, translate and store news articles."""

    articles = collect_news()

    if category:
        articles = [
            article
            for article in articles
            if article["category"] == category
        ]

    result = []
    seen_urls = set()

    for article in articles:
        url = article["url"]

        if not url or url in seen_urls:
            continue

        seen_urls.add(url)

        stored_article = get_article(url)

        if language == "ru":
            if stored_article and stored_article.get("translated_title"):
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
