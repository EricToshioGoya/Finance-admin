# End-to-end tests

Playwright tests of the critical flows ([testing strategy](../../docs/03-testing-strategy.md),
section 7) and WCAG 2.1 AA checks with axe-core (RNF-05), run against the API serving the built
web app from one origin ([ADR-0009](../../docs/adr/0009-deployment.md)).

## Run locally

```bash
docker compose up -d                                   # PostgreSQL (repository root)
cd src/frontend && npm ci && npm run api:types && npm run build && cd ../..
cd src/backend && uv run alembic upgrade head
FA_FRONTEND_DIST=$PWD/../frontend/dist uv run uvicorn app.main:create_app --factory --port 8000 &
cd ../../tests/e2e && npm ci && npx playwright install chromium && npx playwright test
```

`E2E_BASE_URL` changes the target (default `http://localhost:8000`). Test names start with the
clause IDs they verify, so the traceability report counts them.
