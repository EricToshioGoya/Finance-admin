# ADR-0007: Central Bank data through ports, cache and retries

- **Status:** Proposed
- **Date:** 2026-12-11

## Context

Conversions need PTAX rates (RB-14); the Brazil scenario needs Focus expectations (RB-30). These
public services can be slow or unavailable, and records must still be saved (RB-15, RNF-08).

## Options considered

1. **Call the API on every request** — always fresh; slow and fragile.
2. **Port + adapter with a local cache table and scheduled retries** — fast reads, resilient.

## Decision

Option 2. The `fx` domain declares `ExchangeRateProvider` and `InflationExpectationProvider`
ports; adapters call the Central Bank APIs with a 5-second timeout. Rates are cached per
currency and date (immutable once published). A scheduled job retries pending records hourly and
refreshes the Focus expectation daily; an advisory lock ensures one runner.

## Consequences

- Easier: deterministic tests with fake providers; offline development with seeded rates.
- Harder: cache and job must be monitored (metrics in RNF-07). The development environment must
  allow the Central Bank hosts.
