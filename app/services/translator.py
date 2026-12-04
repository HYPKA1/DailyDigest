import logging
from functools import lru_cache

import requests


logger = logging.getLogger(__name__)

TRANSLATION_URL = "https://api.mymemory.translated.net/get"


@lru_cache(maxsize=1000)
def _translate(text: str, target: str) -> str:
    response = requests.get(
        TRANSLATION_URL,
        params={
            "q": text,
            "langpair": f"en|{target}"
        },
        timeout=5
    )

    response.raise_for_status()

    data = response.json()

    if str(data.get("responseStatus")) != "200":
        raise ValueError("Translation service error")

    translated = data["responseData"]["translatedText"]

    if not translated:
        raise ValueError("Empty translation")

    return translated


def translate_text(text: str, target: str = "ru") -> str:
    """Translate text with a safe fallback."""

    if not text or target == "en":
        return text

    try:
        return _translate(text, target)

    except Exception as error:
        logger.warning("Translation failed: %s", error)
        return text
    