# Finance Admin — Web app

React single-page app. Architecture: [`docs/03-architecture.md`](../../docs/03-architecture.md);
stack decision: [ADR-0006](../../docs/adr/0006-frontend-stack.md).

## Setup

Requires Node.js 22 and, for the API types, [uv](https://docs.astral.sh/uv/) (backend toolchain).

```bash
cd src/frontend
npm ci
npm run api:types   # generates src/shared/api/schema.d.ts from the backend OpenAPI schema
npm run dev         # http://localhost:5173 — /api is proxied to the API on :8000
```

In production the API serves the built files from the same origin ([ADR-0009](../../docs/adr/0009-deployment.md)):
`npm run build`, then start the API with `FA_FRONTEND_DIST` pointing to `src/frontend/dist`.

## Checks (same as CI)

```bash
npm run api:types && npm run lint && npm run typecheck && npm test && npm run i18n:check && npm run build
```

## Conventions

| Topic | Rule |
|-------|------|
| Texts | Every visible string comes from `src/i18n/en-US.json` and `src/i18n/pt-BR.json`; keys are typed |
| Money | Decimal strings from the API, formatted with `formatMoney` (`Intl`); no arithmetic in the browser |
| API | Typed client in `src/shared/api/client.ts`; CSRF header added to state-changing requests |
| Theme | CSS variables in `src/index.css`; `data-theme` on `<html>`; no inline scripts (CSP) |
| Tests | Vitest + Testing Library; names start with the clause ID (`rf_17_2 ...`) |
