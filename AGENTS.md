# Agent notes

This file is for people and coding agents working in this repository.

## Run, test, and lint

```sh
cp .env.example .env
docker compose up --build -d
docker compose exec app ingest

uv sync --locked
# With Ollama running and DATABASE_URL pointing to a local database:
uv run label --limit 20
uv run ruff check
uv run ruff format --check
uv run pytest
```

Tests and lint should pass without Docker, Postgres, or network access.
Do not add deploy work until a later pull request.

## Layout

- `src/news_sentiment/`: application code (config, models, RSS ingestion, API)
- `alembic/`: database migrations
- `tests/`: pytest tests and RSS fixtures
- `docs/adr/`: short decision records
- `Dockerfile` and `docker-compose.yml`: app plus Postgres

## Conventions

- Keep pull requests small and focused on one change. Open them from a
  feature branch; do not push commits to `main`.
- Use imperative commit messages, such as "Add RSS ingestion".
- Record non-obvious decisions in `docs/adr/`.
- Keep the code simple enough that a student can explain every file in an
  interview. Prefer a few plain modules over extra layers, and delete code
  rather than adding abstractions.
