# News Sentiment Backtest

Live demo: not published yet. The public URL will go here once the app is
deployed.

Does the sentiment of a headline tell us anything about how the mentioned
stock or cryptocurrency moves afterward? The plan is to collect headlines,
tag them with an LLM, then compare those tags with later price changes.

The app collects RSS and Atom entries, labels headlines by ticker, and
serves both through an API. The price backtest is still planned.

## Run locally

Copy the environment file, start the app and database with Docker Compose,
then run ingestion when you want to collect headlines. The app runs database
migrations at startup.

```sh
cp .env.example .env
docker compose up --build -d
docker compose exec app ingest
curl http://localhost:8000/health
curl 'http://localhost:8000/items?limit=10'
```

`DATABASE_URL` uses the Compose Postgres service by default in `.env.example`.
The app reads settings from environment variables, which Compose loads from
`.env`. Set `RSS_FEEDS` to a comma-separated list of feed URLs to override
the defaults.

- [CoinDesk](https://www.coindesk.com/arc/outboundfeeds/rss/)
- [Cointelegraph](https://cointelegraph.com/rss)
- [CNBC Top News](https://www.cnbc.com/id/100003114/device/rss/rss.html)

Ingestion stores entries whose title or summary matches a tracked ticker and
skips URLs already in the database. The fetched count includes all entries
read from the feeds. The skipped count includes duplicates and entries that
didn't meet the storage criteria.

`/items` returns up to 50 items by default and accepts limits from 1 to 100.
It sorts by publication time, using fetch time when the feed omitted it.
Each item includes its labels. Use `/items/{id}/labels` to fetch the labels
for one item.

## Label headlines

Start Ollama and pull the default model with `ollama pull llama3.2`.
For a host-side run, use a local SQLite database so the CLI can reach Ollama
at `http://localhost:11434/v1`.

```sh
uv sync --locked
export DATABASE_URL=sqlite:///news.db
uv run alembic upgrade head
uv run ingest
uv run label --limit 20
```

The limit counts new item and ticker pairs. The summary counts labels,
failures, and previously stored pairs encountered while filling the batch.
A failed pair also has a stored row and is skipped on subsequent runs.

To use Groq or Gemini, set `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL`
using the examples in `.env.example`. For Compose, set them in `.env` before
starting or recreating the app, then run `docker compose exec app label` to
label entries in the Compose Postgres database.

## Local checks

With Python 3.12 or newer and uv, run the checks without Docker, Postgres, or
feed access.

```sh
uv sync --locked
uv run ruff check
uv run pytest
```

This project was built with AI coding assistance.
