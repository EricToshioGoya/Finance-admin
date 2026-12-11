# ADR-0002: Backend stack: Python, FastAPI, SQLAlchemy, Alembic

- **Status:** Accepted
- **Date:** 2026-12-11

## Context

The backend implements financial rules, integrations with Central Bank APIs and the retirement
calculations. The product owner targets quant and data roles, where Python is the main language.

## Options considered

1. **Java + Spring Boot** — strong typing and common in banks; heavier for a solo alpha.
2. **Node.js + NestJS** — one language with the frontend; weaker decimal and numeric ecosystem.
3. **Python 3.12 + FastAPI + SQLAlchemy 2.0 + Alembic + Pydantic v2** — native `Decimal`,
   automatic OpenAPI, typed models, mature migrations, scientific libraries for future ML
   features (#26, #27).

## Decision

Option 3, approved in the project plan. Type checking with mypy (strict) and linting with ruff
compensate for dynamic typing.

## Consequences

- Easier: decimal math, OpenAPI-generated client types, future data/ML features.
- Harder: performance is lower than JVM — irrelevant at the alpha scale (RNF-01 budget is 2 s).
