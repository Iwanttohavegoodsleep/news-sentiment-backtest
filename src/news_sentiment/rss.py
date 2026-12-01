import re
from datetime import UTC, datetime
from html.parser import HTMLParser
from urllib.request import Request, urlopen

import feedparser
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from news_sentiment.models import NewsItem

TICKER_KEYWORDS = {
    "BTC": ("btc", "bitcoin"),
    "ETH": ("eth", "ethereum", "ether"),
    "NVDA": ("nvda", "nvidia"),
    "SPY": ("spy", "s&p 500", "s&p500"),
    "AAPL": ("aapl", "apple"),
    "MSFT": ("msft", "microsoft"),
    "GOOGL": ("googl", "goog", "google", "alphabet"),
    "AMZN": ("amzn", "amazon"),
    "META": ("meta", "facebook"),
    "TSLA": ("tsla", "tesla"),
}


class SummaryText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def match_tickers(title: str, summary: str = "") -> list[str]:
    parser = SummaryText()
    parser.feed(summary)
    content = " ".join((title, *parser.parts))
    return [
        ticker
        for ticker, keywords in TICKER_KEYWORDS.items()
        if any(
            re.search(rf"\b{re.escape(word)}\b", content, re.IGNORECASE)
            for word in keywords
        )
    ]


def fetch_feed(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "news-sentiment-rss/0.1"})
    with urlopen(request, timeout=15) as response:
        return response.read()


def parse_feed(xml: bytes, feed_url: str) -> tuple[int, list[NewsItem]]:
    """Count all entries and keep only those with a title, URL and tracked ticker."""
    feed = feedparser.parse(xml)
    if feed.bozo and not feed.entries and not feed.version:
        raise ValueError("could not parse RSS or Atom feed")

    source = feed.feed.get("title") or feed_url
    fetched_at = datetime.now(UTC)
    items = []
    for entry in feed.entries:
        title = entry.get("title", "").strip()
        url = entry.get("link", "").strip()
        tickers = match_tickers(title, entry.get("summary", ""))
        if not (url and title and tickers):
            continue
        published = entry.get("published_parsed")
        items.append(
            NewsItem(
                source=source,
                url=url,
                title=title,
                published_at=datetime(*published[:6], tzinfo=UTC)
                if published
                else None,
                tickers=tickers,
                fetched_at=fetched_at,
            )
        )
    return len(feed.entries), items


def insert_new_items(session: Session, items: list[NewsItem]) -> int:
    insert = {"postgresql": pg_insert, "sqlite": sqlite_insert}[
        session.get_bind().dialect.name
    ]
    inserted = 0
    for item in items:
        statement = insert(NewsItem).values(
            source=item.source,
            url=item.url,
            title=item.title,
            published_at=item.published_at,
            tickers=item.tickers,
            fetched_at=item.fetched_at,
        )
        result = session.execute(
            statement.on_conflict_do_nothing(index_elements=["url"])
        )
        inserted += result.rowcount
    return inserted
