# CLAUDE.md — Project Constitution (v1)

This file is the constitution of **Finance Admin**. Every contributor — human or
coding agent — must read it before working on the repository. When this file
conflicts with any other instruction in the repository, this file wins.

## 1. Project summary

Web application for personal finance management (alpha: **Personal** mode).
Users record income, expenses and investments; the system computes the cash
balance and net worth and renders dynamic charts. A **Business** mode is planned.

- Requirements and context: `docs/` (catalog of IDs: `docs/02-requirements.md`)
- Domain vocabulary: glossary in `docs/02-domain-model.md` — use these terms in code
- Architecture: `docs/03-architecture.md`; security: `docs/03-security.md`;
  testing: `docs/03-testing-strategy.md`
- Specs, plans and tasks: `.specify/`
- Decisions: `docs/adr/`

## 2. Mandatory workflow (Spec-Driven Development)

1. **Spec first.** No behavior is implemented without a numbered EARS clause in
   `docs/02-requirements.md` (catalog, source of truth for IDs) and a slice spec in
   `.specify/specs/` that references those IDs.
2. **Plan.** Each spec has a plan in `.specify/plans/` describing the technical approach.
3. **Tasks.** The plan is broken into tasks in `.specify/tasks/`; each task maps to a GitHub issue
   with acceptance criteria.
4. **Implement** on a branch named `feature/<issue-id>-<short-description>`.
5. **Verify.** Every `SHALL` clause has at least one automated test that references the clause ID.
6. **Review.** Every change reaches `main` through a reviewed pull request.

Traceability chain: **EARS clause → issue → branch → commits → PR → tests**.

## 3. Non-negotiable rules

1. **Spec and code change in the same PR.** A behavior change without a spec update is rejected.
2. **Money is never `float`.** Use `Decimal` (Python) and integer minor units or decimal strings
   over the wire. Every amount carries an ISO 4217 currency code.
3. **Data isolation.** Every query is scoped by `workspace_id`; a user never reads another user's data.
4. **Domain rules live in the domain/service layer**, never in routes or UI components.
5. **`main` is always green.** CI must pass before merge.
6. **No secrets in the repository.** Configuration comes from environment variables.
7. **English in code, docs, commits and PRs.** User-facing text is translated (pt-BR and en-US);
   no hard-coded UI strings.
8. **Small PRs.** One issue per PR whenever possible.
9. **Clean UI.** Minimal information per screen; new visual elements must justify their presence.
10. **Dependency rule.** `domain` imports no framework, database or HTTP code; modules use each
    other only through their `application` layer ([ADR-0001](docs/adr/0001-modular-monolith.md)).
11. **No security shortcuts.** Never log personal data or amounts; never disable CSRF, auth or
    workspace scoping; never skip, disable or weaken a test or CI gate to get green.

## 4. Coding standards

### Python (backend)

- Python 3.12, FastAPI, SQLAlchemy 2.0 (typed ORM), Pydantic v2, Alembic.
- `ruff` for lint and format (rule sets include `S` security); `mypy --strict` with no untyped defs.
- Money: the `Money` value object; amounts are `Decimal`; rounding half-to-even at boundaries.
- Errors: domain raises typed exceptions with a stable code (`<module>.<reason>`, e.g.
  `contribution.above_available`); the API maps them to RFC 9457 problem details.
- Time: inject the `Clock`; never call `datetime.now()` in domain or application code.
- Tests: `test_<clause_id>_<behavior>` (e.g. `test_rf_09_3_...`, `test_rb_07_...`).

### TypeScript (frontend)

- React, TypeScript `strict`, Vite, Tailwind, TanStack Query, Recharts, react-i18next.
- ESLint and `tsc --noEmit` clean; API types generated from the OpenAPI schema.
- No business rules or money arithmetic in the frontend; money arrives as decimal strings and is
  only formatted with `Intl`.
- Every visible string comes from `src/i18n/<locale>.json`; error codes are translated, never
  backend sentences.

### API

- `/api/v1`, JSON, money as `{"amount": "<decimal string>", "currency": "<ISO 4217>"}`,
  ISO 8601 dates, UUID identifiers, problem details for errors.

## 5. Repository map

```text
.specify/specs/      EARS specifications (source of truth for behavior)
.specify/plans/      Technical plans per spec
.specify/tasks/      Task breakdowns per plan
.specify/templates/  Templates for the three artifacts above
docs/                Vision, requirements, architecture, security, testing
docs/adr/            Architecture Decision Records
src/backend/         FastAPI application
src/frontend/        React application
tests/               Integration and end-to-end tests
```

## 6. Current phase

**Phase 4 — Implementation in slices.** S1 (authentication and workspace), S2 (categories),
S3 (income and expense entries) and S11/S12 (language and theme preferences) are implemented
(`.specify/*/s1-auth-workspace.md`, `.specify/*/s2-categories.md`, `.specify/*/s3-entries.md`,
`.specify/*/s11-s12-preferences.md`); next slices follow the backlog (S4 recurring entries, #39).
Use cases: `docs/02-use-cases.md`.

## 7. Commands

Run from the repository root unless stated otherwise. CI runs the same checks
(`.github/workflows/ci.yml`).

```bash
docker compose up -d                       # PostgreSQL 16 and Mailpit (e-mails on :8025)

# Backend (src/backend; details in src/backend/README.md)
cd src/backend && cp .env.example .env && uv sync
uv run alembic upgrade head                # apply migrations
uv run uvicorn app.main:create_app --factory --reload
uv run ruff format --check . && uv run ruff check .
uv run mypy app tests migrations
uv run lint-imports                        # architecture boundaries
uv run alembic check                       # models and migrations in sync
FA_DATABASE_URL=postgresql+psycopg://finance:finance@localhost:5432/finance_test \
  uv run pytest --cov

# Traceability (clause -> tests); gates specs with Status: Implemented
python scripts/traceability.py
```

```bash
# Frontend (src/frontend; details in src/frontend/README.md)
cd src/frontend && npm ci
npm run api:types                          # API types from the backend OpenAPI (needs uv)
npm run dev                                # http://localhost:5173, /api proxied to :8000
npm run lint && npm run typecheck && npm test && npm run i18n:check && npm run build

# End to end (tests/e2e; API on :8000 serving src/frontend/dist, see tests/e2e/README.md)
cd tests/e2e && npm ci && npx playwright install chromium && npx playwright test
```
