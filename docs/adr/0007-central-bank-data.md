# ADR-0007: Central Bank data through ports, cache and retries

- **Status:** Accepted
- **Date:** 2026-12-11

## Context

Conversions need PTAX rates (RB-14); the Brazil scenario needs Focus expectations (RB-30). These
public services can be slow or unavailable, and records must still be saved (RB-15, RNF-08).
Pending rates must be retried at least once per hour (RB-15). The deployed API may be stopped
when idle ([ADR-0009](0009-deployment.md)), so an in-process timer cannot guarantee that cadence.

## Options considered

1. **Call the API on every request** — always fresh; slow and fragile.
2. **Port + adapter with a local cache table and scheduled retries** — fast reads, resilient.

## Decision

Option 2. The `fx` domain declares `ExchangeRateProvider` and `InflationExpectationProvider`
ports; adapters call the Central Bank APIs with a 5-second timeout. Rates are cached per
currency and date (immutable once published).

Jobs (pending-rate retries, Focus refresh, expired-session cleanup) are idempotent application
services exposed through an internal endpoint (`POST /api/internal/jobs/{job}`) that requires a
bearer token from an environment variable. An external scheduler triggers them: a scheduled
GitHub Actions workflow in deployment (hourly retries, daily Focus refresh and cleanup), the same
endpoint called manually or by a compose service locally. The call also wakes an idle API. A
PostgreSQL advisory lock ensures one runner per job.

## Consequences

- Easier: deterministic tests with fake providers; offline development with seeded rates; jobs
  run even when the API is idle; no scheduler inside the API process.
- Harder: cache and job must be monitored (metrics in RNF-07); the job token is a secret to
  rotate; GitHub scheduled workflows can start a few minutes late and are disabled after 60 days
  without repository activity. The development environment must allow the Central Bank hosts.
