from app.database.db import get_connection


def save_article(article: dict) -> None:
    """Save an article or update its translation."""

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO articles (
                title,
                translated_title,
                url,
                source,
                category,
                published
            )
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                translated_title = COALESCE(
                    excluded.translated_title,
                    articles.translated_title
                )
        """, (
            article["title"],
            article.get("translated_title"),
            article["url"],
            article["source"],
            article["category"],
            article.get("published")
        ))

        connection.commit()

    finally:
        connection.close()


def get_article(url: str) -> dict | None:
    """Find an article by its URL."""

    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM articles WHERE url = ?",
            (url,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def get_articles() -> list[dict]:
    """Return stored articles."""

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT * FROM articles
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
