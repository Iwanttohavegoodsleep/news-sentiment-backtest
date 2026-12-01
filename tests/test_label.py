from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from news_sentiment.label import label_items
from news_sentiment.models import Base, NewsItem, SentimentLabelRow

VALID = '{"label":"bullish","reason":"  Demand rose  "}'


class FakeProvider:
    def __init__(self, *responses):
        self.responses = iter(responses)
        self.prompts = []

    def complete(self, prompt):
        self.prompts.append(prompt)
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(
            NewsItem(
                source="Example",
                url="https://example.com/news",
                title="Bitcoin and Ethereum demand rose",
                tickers=["BTC", "ETH"],
                fetched_at=datetime.now(UTC),
            )
        )
        session.commit()
        yield session
    engine.dispose()


@pytest.mark.parametrize(
    "first_responses",
    [
        (VALID,),
        ("bad JSON", f"```json\n{VALID}\n```"),
        (RuntimeError("Unavailable"), VALID),
    ],
)
def test_stores_valid_label_and_retries_once(session, first_responses):
    provider = FakeProvider(*first_responses)
    assert label_items(session, provider, "test-model", limit=1) == (1, 0, 0)
    row = session.scalars(select(SentimentLabelRow)).one()
    assert (row.item_id, row.ticker, row.status) == (1, "BTC", "ok")
    assert (row.label, row.reason, row.model) == (
        "bullish",
        "Demand rose",
        "test-model",
    )
    assert row.created_at is not None
    assert len(provider.prompts) == len(first_responses)
    assert provider.prompts == [provider.prompts[0]] * len(first_responses)
    assert '"ticker": "BTC"' in provider.prompts[0]
    assert "Bitcoin and Ethereum demand rose" in provider.prompts[0]


@pytest.mark.parametrize(
    "invalid",
    [
        '{"label":"unknown","reason":"Demand rose"}',
        '{"label":"neutral","reason":" "}',
        '{"label":"neutral","reason":"' + "a" * 201 + '"}',
    ],
)
def test_persists_failure_and_continues(session, invalid):
    provider = FakeProvider("bad JSON", invalid, VALID)
    assert label_items(session, provider, "test-model", limit=2) == (1, 1, 0)
    failed, ok = session.scalars(
        select(SentimentLabelRow).order_by(SentimentLabelRow.id)
    )
    assert (failed.ticker, failed.status, failed.label) == ("BTC", "failed", None)
    assert "ValidationError" in failed.reason
    assert len(failed.reason) <= 200
    assert (ok.ticker, ok.status) == ("ETH", "ok")
    assert provider.prompts[0] == provider.prompts[1]
    assert '"ticker": "ETH"' in provider.prompts[2]

    rerun = FakeProvider()
    assert label_items(session, rerun, "other-model", limit=2) == (0, 0, 2)
    assert rerun.prompts == []
    assert failed.model == ok.model == "test-model"


def test_skipped_pair_does_not_use_batch_limit(session):
    assert label_items(session, FakeProvider(VALID), "test-model", limit=1) == (1, 0, 0)
    provider = FakeProvider(VALID)
    assert label_items(session, provider, "test-model", limit=1) == (1, 0, 1)
    assert len(provider.prompts) == 1
    assert '"ticker": "ETH"' in provider.prompts[0]
