from datetime import UTC, datetime

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from news_sentiment.api import app
from news_sentiment.db import get_session
from news_sentiment.models import Base, NewsItem


def test_health_without_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_items_newest_first_with_limit():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    published = datetime(2026, 11, 23, tzinfo=UTC)
    fetched = datetime(2026, 11, 24, tzinfo=UTC)
    with Session(engine) as session:
        for title, published_at in [
            ("Bitcoin today", None),
            ("Bitcoin yesterday", published),
        ]:
            session.add(
                NewsItem(
                    source="Example",
                    url=f"https://example.com/{title.split()[-1]}",
                    title=title,
                    published_at=published_at,
                    tickers=["BTC"],
                    fetched_at=fetched,
                )
            )
        session.commit()

    def test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = test_session
    try:
        client = TestClient(app)
        response = client.get("/items?limit=1")
        assert response.status_code == 200
        assert response.json() == [
            {
                "id": 1,
                "source": "Example",
                "url": "https://example.com/today",
                "title": "Bitcoin today",
                "published_at": None,
                "tickers": ["BTC"],
                "fetched_at": "2026-11-24T00:00:00Z",
            }
        ]
        assert client.get("/items?limit=101").status_code == 422
    finally:
        del app.dependency_overrides[get_session]
