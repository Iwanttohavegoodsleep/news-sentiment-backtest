from collections.abc import Iterator
from functools import cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from news_sentiment.config import database_url


@cache
def get_engine() -> Engine:
    return create_engine(database_url())


def get_session() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield session
