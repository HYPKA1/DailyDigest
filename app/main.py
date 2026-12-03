import json

from app.services.news import collect_news


def main():
    articles = collect_news()

    print(
        json.dumps(
            articles,
            indent=4,
            ensure_ascii=False
        )
    )


if __name__ == "__main__":
    main()
