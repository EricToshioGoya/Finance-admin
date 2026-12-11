# ADR-0008: Balances and net worth computed on read

- **Status:** Proposed
- **Date:** 2026-12-11

## Context

Cash balance, available to invest, net worth, budget usage and goal progress derive from records
(RB-07 – RB-23). Records can be edited or back-dated at any time, including scheduled ones (RB-17).

## Options considered

1. **Store running balances** — fast reads; every edit or back-dated record must recompute
   history, risk of drift.
2. **Compute on read** with indexed aggregate queries — always consistent; cost grows with data.

## Decision

Option 2 for the alpha. Indexes on `(workspace_id, date)`; month-end series computed with
window functions. A materialized cache is introduced only if RNF-01 measurements (#46) fail.

## Consequences

- Easier: a single source of truth; no reconciliation jobs.
- Harder: query performance must be measured with 24 months / 1,000 records (RNF-01).
