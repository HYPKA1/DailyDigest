import json
from contextlib import closing

from app.database.db import get_connection


def get_or_create_user(chat_id: str) -> dict:
    """Get an existing user or create a new one."""

    with closing(get_connection()) as connection:
        with connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO users (chat_id)
                VALUES (?)
                """,
                (chat_id,)
            )

            row = connection.execute(
                """
                SELECT * FROM users
                WHERE chat_id = ?
                """,
                (chat_id,)
            ).fetchone()

    user = dict(row)
    user["categories"] = json.loads(user["categories"])
    user["subscribed"] = bool(user["subscribed"])

    return user
