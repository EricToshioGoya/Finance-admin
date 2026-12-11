# Finance Admin API

FastAPI backend. Architecture: [`docs/03-architecture.md`](../../docs/03-architecture.md).

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Docker.

```bash
docker compose up -d          # from the repository root: PostgreSQL 16 and Mailpit
cd src/backend
cp .env.example .env
uv sync                       # Python 3.12 and dependencies from uv.lock
uv run alembic upgrade head   # apply migrations
uv run uvicorn app.main:create_app --factory --reload
```

## Checks (same as CI)

```bash
uv run ruff format --check . && uv run ruff check .
uv run mypy app tests migrations
uv run lint-imports
FA_DATABASE_URL=postgresql+psycopg://finance:finance@localhost:5432/finance_test \
  uv run pytest --cov
```
