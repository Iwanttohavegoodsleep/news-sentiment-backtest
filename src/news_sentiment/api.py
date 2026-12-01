from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, FastAPI, Query
from pydantic import BaseModel, ConfigDict, field_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from news_sentiment.db import get_session
from news_sentiment.models import NewsItem

app = FastAPI()


class Item(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    url: str
    title: str
    published_at: datetime | None
    tickers: list[str]
    fetched_at: datetime

    @field_validator("published_at", "fetched_at")
    @classmethod
    def restore_sqlite_timezone(cls, value: datetime | None) -> datetime | None:
        # SQLite returns naive datetimes even for UTC values.
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/items", response_model=list[Item])
def list_items(
    session: Annotated[Session, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[NewsItem]:
    newest = func.coalesce(NewsItem.published_at, NewsItem.fetched_at)
    statement = (
        select(NewsItem).order_by(newest.desc(), NewsItem.id.desc()).limit(limit)
    )
    return list(session.scalars(statement))
