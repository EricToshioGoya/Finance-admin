# ADR-0003: PostgreSQL as the database

- **Status:** Accepted
- **Date:** 2026-12-11

## Context

Records are relational (workspace → categories → entries), need exact decimals, transactions
across movements and valuations, and aggregations by month for balances and charts.

## Options considered

1. **SQLite** — zero setup; weak concurrency and no advisory locks for the scheduler.
2. **MongoDB** — flexible documents; relational integrity and decimal aggregates are harder.
3. **PostgreSQL 16** — `NUMERIC`, transactions, window functions, advisory locks, free hosted
   tiers available.

## Decision

Option 3. Amounts as `NUMERIC(18,2)`, exchange rates as `NUMERIC(12,4)`, retirement rates as
`NUMERIC(9,6)`. Schema changes only through Alembic migrations (RNF-08).

## Consequences

- Easier: integrity constraints (unique category names per kind, RB-04) in the database too.
- Harder: integration tests need a PostgreSQL instance — provided by a CI service container.
