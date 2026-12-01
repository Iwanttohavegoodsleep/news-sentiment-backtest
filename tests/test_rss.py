from datetime import UTC, datetime
from pathlib import Path

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from news_sentiment.models import Base, NewsItem
from news_sentiment.rss import insert_new_items, match_tickers, parse_feed

FIXTURE = Path(__file__).parent / "fixtures" / "market.xml"
FEED_URL = "https://example.com/rss"


def test_parse_feed():
    count, items = parse_feed(FIXTURE.read_bytes(), FEED_URL)

    assert count == 3
    assert len(items) == 2
    first, second = items
    assert first.source == "Market Example"
    assert first.url == "https://example.com/nvidia-bitcoin"
    assert first.title == "Nvidia rises as Bitcoin holds steady"
    assert first.published_at == datetime(2026, 11, 23, 16, tzinfo=UTC)
    assert first.tickers == ["BTC", "NVDA"]
    assert first.fetched_at.tzinfo is UTC
    assert second.tickers == ["SPY"]
    assert second.published_at is None


@pytest.mark.parametrize(
    ("title", "summary", "expected"),
    [
        ("$BTC and Ethereum gain", "", ["BTC", "ETH"]),
        ("Apple and Microsoft rise", "<p>Tesla slips</p>", ["AAPL", "MSFT", "TSLA"]),
        ("GOOG, AMZN and Facebook", "", ["GOOGL", "AMZN", "META"]),
        ("Whether the pineapple crop grows", '<a href="/bitcoin">Read more</a>', []),
    ],
)
def test_match_tickers(title, summary, expected):
    assert match_tickers(title, summary) == expected


def test_duplicate_url_does_not_update_existing_item():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    _, (item, _) = parse_feed(FIXTURE.read_bytes(), FEED_URL)
    original_title = item.title

    with Session(engine) as session:
        assert insert_new_items(session, [item]) == 1
        session.commit()
        item.title = "Different headline"
        assert insert_new_items(session, [item]) == 0
        session.commit()
        assert [row.title for row in session.scalars(select(NewsItem))] == [
            original_title
        ]
