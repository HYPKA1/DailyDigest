import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "data" / "daily_digest.db"


def get_connection() -> sqlite3.Connection:
    """Create a database connection."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_db() -> None:
    """Initialize database tables."""

    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                translated_title TEXT,
                url TEXT NOT NULL UNIQUE,
                source TEXT NOT NULL,
                category TEXT NOT NULL,
                published TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS deliveries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_url TEXT NOT NULL,
                chat_id TEXT NOT NULL,
                sent_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(article_url, chat_id)
            );
            CREATE TABLE IF NOT EXISTS users (
                chat_id TEXT PRIMARY KEY,
                language TEXT NOT NULL DEFAULT 'ru',
                categories TEXT NOT NULL DEFAULT '["world", "technology", "ai", "python", "programming", "security", "science"]',
                news_limit INTEGER NOT NULL DEFAULT 5,
                subscribed INTEGER NOT NULL DEFAULT 1,
                delivery_time TEXT NOT NULL DEFAULT '08:00',
                timezone TEXT NOT NULL DEFAULT 'Asia/Ho_Chi_Minh',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
        """)

        connection.commit()

    finally:
        connection.close()
