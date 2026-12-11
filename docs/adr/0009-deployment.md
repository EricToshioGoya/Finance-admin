# ADR-0009: Deployment on free-tier managed services

- **Status:** Proposed
- **Date:** 2026-12-11

## Context

The project must be publicly accessible for reviewers (SC-6) at no cost, and runnable locally
with one command (SC-5).

## Options considered

1. **Single VPS** — full control; maintenance and cost.
2. **Managed free tiers:** static hosting for the web app, a container platform for the API and a
   managed PostgreSQL — candidates: Cloudflare Pages or Vercel (web), Render (API), Neon or
   Supabase (database).

## Decision

Option 2, with the concrete providers chosen at the first deployment after checking their
current free-tier limits. Locally, `docker compose up` starts database, API and web app. Images
are built in CI; configuration only through environment variables.

## Consequences

- Easier: zero cost, HTTPS by default, automatic deploys from `main`.
- Harder: free tiers may sleep when idle (slow first request) and have storage limits; daily
  backups (RNF-08) depend on the database provider's plan.
