# ADR-0004: Money as decimal value object end to end

- **Status:** Accepted
- **Date:** 2026-12-11

## Context

Binary floating point cannot represent values such as 0.10 exactly; rounding errors in balances
are unacceptable (RNF-02). Records use BRL, USD and EUR (RB-02).

## Options considered

1. **Integer minor units (cents)** — exact; awkward for rates and for USD↔EUR cross rates.
2. **Float everywhere** — simple; incorrect results. Rejected.
3. **`Decimal` value object `Money(amount, currency)`** in the domain, `NUMERIC` in the database
   and decimal strings in JSON.

## Decision

Option 3. Arithmetic between different currencies raises an error unless converted through the
`fx` module. Rounding half-to-even to 2 decimal places at storage and display boundaries. The
frontend never computes money; it only formats values received from the API.

## Consequences

- Easier: correctness, explicit currency in every amount, property-based tests of invariants.
- Harder: every API schema must declare money fields as strings; client formatting helper needed.
