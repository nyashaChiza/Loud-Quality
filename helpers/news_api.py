from config.settings import get_settings
import requests
import json

from dataclasses import dataclass

settings = get_settings()

@dataclass
class News:
    uuid: str
    title: str
    published_at: str
    publisher: str


@dataclass
class Article:
    uuid: str
    title: str
    description: str
    url: str
    thumbnail: str
    published_at: str
    body: str
    publisher: str = ""

    @property
    def paragraphs(self):
        """Body split into non-empty paragraphs for display."""
        return [p.strip() for p in (self.body or "").splitlines() if p.strip()]

def get_news():
    API_KEY = settings.FREE_NEWS_API_KEY
    URL = "https://api.freenewsapi.io/v1/news"

    headers = {
        "x-api-key": API_KEY,
    }
    params = {
        "topic": "music",
        "language": "en",
        "country": "US",
    }

    response = requests.get(URL, headers=headers, params=params, timeout=10)
    response.raise_for_status()
    data = json.loads(response.text)
    articles = []
    for article in data.get("data", []):
        news_item = News(
            uuid=article.get("uuid", ""),
            title=article.get("title", ""),
            publisher=article.get("publisher", ""),
            published_at=article.get("published_at", "")[:16],

        )
        articles.append(news_item)
    return articles


def get_article(uuid:str):
    API_KEY = settings.FREE_NEWS_API_KEY
    URL = "https://api.freenewsapi.io/v1/details"

    headers = {
        "x-api-key": API_KEY,
    }
    params = {
        "uuid": uuid,
    }

    response = requests.get(URL, headers=headers, params=params, timeout=10)
    response.raise_for_status()
    data = json.loads(response.text)
    article = data.get("data", {})
    if article:
        return Article(
            uuid=article.get("uuid", ""),
            title=article.get("title") or "",
            description=article.get("description") or "",
            url=article.get("original_url") or "",
            thumbnail=article.get("thumbnail") or "",
            published_at=(article.get("published_at") or "")[:16],
            body=article.get("body") or "",
            publisher=article.get("publisher") or "",
        )
    return None
