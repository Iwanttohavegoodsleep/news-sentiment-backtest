from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, field_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from news_sentiment.db import get_session
from news_sentiment.models import NewsItem, SentimentLabelRow

app = FastAPI()


def restore_sqlite_timezone(value: datetime | None) -> datetime | None:
    # SQLite returns naive datetimes even for UTC values.
    if value is not None and value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


class ItemLabel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    ticker: str
    label: str | None
    reason: str
    model: str
    created_at: datetime
    status: str

    _restore_timezone = field_validator("created_at")(restore_sqlite_timezone)


class Item(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    url: str
    title: str
    published_at: datetime | None
    tickers: list[str]
    fetched_at: datetime

    labels: list[ItemLabel]

    _restore_timezone = field_validator("published_at", "fetched_at")(
        restore_sqlite_timezone
    )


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
        select(NewsItem)
        .options(selectinload(NewsItem.labels))
        .order_by(newest.desc(), NewsItem.id.desc())
        .limit(limit)
    )
    return list(session.scalars(statement))


@app.get("/items/{id}/labels", response_model=list[ItemLabel])
def list_item_labels(
    id: int, session: Annotated[Session, Depends(get_session)]
) -> list[SentimentLabelRow]:
    item = session.get(NewsItem, id)
    if item is None:
        raise HTTPException(status_code=404, detail="News item not found")
    return item.labels
