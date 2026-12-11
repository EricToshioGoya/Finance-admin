# ADR-0009: Deployment on free-tier managed services

- **Status:** Accepted
- **Date:** 2026-12-11

## Context

The project must be publicly accessible for reviewers (SC-6) at no cost, and runnable locally
with one command (SC-5). Session cookies must be first-party ([ADR-0005](0005-authentication-sessions.md)),
and the deployed database needs an automated daily backup kept for 7 days (RNF-08).

## Options considered

1. **Single VPS** — full control; maintenance and cost.
2. **Managed free tiers:** one container platform for the API, which also serves the built web
   app, and a managed PostgreSQL — candidates: Render (container), Neon or Supabase (database).
3. **Separate static hosting for the web app** (Cloudflare Pages or Vercel) — fast CDN, but the
   web app and the API end up on different sites, which breaks first-party session cookies
   unless a proxy or custom domain is added.

## Decision

Option 2, with the concrete providers chosen at the first deployment after checking their
current free-tier limits. The production image builds the React app and FastAPI serves it as
static files, so web app and API share one origin (`/` and `/api/v1`). Locally,
`docker compose up` starts database, API and web app (Vite dev server proxying `/api`). Images
are built in CI; configuration only through environment variables.

Backups do not depend on the provider's plan: a scheduled GitHub Actions workflow runs
`pg_dump` daily, encrypts the dump with a key stored as a repository secret and keeps it as a
workflow artifact for 7 days. A restore is tested before the first public release.

## Consequences

- Easier: zero cost, HTTPS by default, automatic deploys from `main`, one service to deploy,
  no CORS and first-party cookies.
- Harder: free tiers may sleep when idle (slow first request; jobs are triggered externally, see
  [ADR-0007](0007-central-bank-data.md)) and have storage limits; static files are not served from
  a CDN; the backup workflow and its encryption key must be maintained.
