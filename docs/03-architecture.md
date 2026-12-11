# 03 — Architecture

How the alpha is built. Decisions and their trade-offs are recorded as ADRs in
[`adr/`](adr/README.md); requirements in [02-requirements.md](02-requirements.md);
domain concepts in [02-domain-model.md](02-domain-model.md).

## 1. Architectural drivers and technical decisions

### Drivers

The requirements, rules and scenarios that weigh most on the structure (inputs: requirements,
domain model and [use cases](02-use-cases.md)).

| Driver | Source | Architectural consequence |
|--------|--------|---------------------------|
| Exact money and FX conversion | RNF-02, RB-07, RB-14 | `Money` value object in the domain; decimal end to end ([ADR-0004](adr/0004-money-representation.md)) |
| Strict data isolation | RB-03 | Every repository method takes `workspace_id`; enforced by tests |
| Testable business rules | RNF-09, constitution | Domain layer free of frameworks and I/O ([ADR-0001](adr/0001-modular-monolith.md)) |
| External Central Bank data that may fail | RB-14, RB-15, RB-30, RNF-08 | Ports and adapters, local cache, pending-rate retries ([ADR-0007](adr/0007-central-bank-data.md)) |
| Revocable sessions, password reset ends sessions | RF-20.2, RNF-03 | Server-side sessions in the database ([ADR-0005](adr/0005-authentication-sessions.md)) |
| p95 < 2 s with 1,000 records | RNF-01 | Balances computed on read with indexed aggregates ([ADR-0008](adr/0008-derived-values-on-read.md)) |
| Bilingual UI, clean design | RF-17, RNF-05, RNF-10 | Backend returns error codes, frontend translates ([ADR-0006](adr/0006-frontend-stack.md)) |
| Solo developer, free hosting | Constraints | One deployable service serving API and web app from one origin, one database ([ADR-0009](adr/0009-deployment.md)) |

### Technical decisions

Concrete choices that answer the drivers. **ADR rule (reversibility):** a decision gets an ADR
when undoing it would require a data migration or rewriting a layer; cheap-to-reverse decisions
are recorded only here.

| ID | Decision | Driver | Origin | ADR |
|----|----------|--------|--------|-----|
| DA-01 | Modular monolith; `domain / application / infrastructure / api` layers per module; domain free of frameworks; boundaries enforced by import-linter | Testable rules, solo developer | RNF-09, constraints, domain model | [0001](adr/0001-modular-monolith.md) |
| DA-02 | Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2 | Decimal math, OpenAPI, data/ML evolution | RNF-02, RF-24, roadmap #26–#28 | [0002](adr/0002-backend-stack.md) |
| DA-03 | PostgreSQL 16 with `NUMERIC` amounts, constraints mirroring rules (unique names, one workspace per user) | Exact money, integrity, monthly aggregates | RNF-02, RB-03, RB-04, RB-07 | [0003](adr/0003-postgresql.md) |
| DA-04 | `Money` value object; decimal strings in JSON; the browser only formats | Exact money in every layer | RNF-02, RB-01, RB-02 | [0004](adr/0004-money-representation.md) |
| DA-05 | Server-side sessions, `HttpOnly` cookie, CSRF header, identifier rotation, idle 60 min / absolute 12 h | Revocation on reset, throttling | RF-20.2, RNF-03, UC-02, UC-03 | [0005](adr/0005-authentication-sessions.md) |
| DA-06 | React SPA, typed translation keys, theme by CSS variables, no inline scripts | Bilingual instant switch, clean UI, CSP | RF-17, RF-19, RNF-05, RNF-10 | [0006](adr/0006-frontend-stack.md) |
| DA-07 | Central Bank data through ports, immutable rate cache, jobs triggered by an external scheduler with advisory lock | External service may fail; API may sleep | RB-14, RB-15, RB-30, RNF-08, UC-12 | [0007](adr/0007-central-bank-data.md) |
| DA-08 | Cash balance, net worth, budgets and goal progress computed on read with indexed aggregates | Consistency under edits and back-dated or scheduled records | RB-07, RB-13, RB-17, RB-21 – RB-23, RNF-01 | [0008](adr/0008-derived-values-on-read.md) |
| DA-09 | Single origin: the API serves the built web app; free-tier container and database; encrypted daily `pg_dump` | Zero cost, first-party cookies, backups | SC-6, RNF-08, DA-05 | [0009](adr/0009-deployment.md) |
| DA-10 | Every repository method requires `workspace_id`; access to another workspace answers "not found"; isolation test per endpoint | Strict data isolation | RB-03, SEC-07 | — |
| DA-11 | The exchange rate applied to a record is stored with it and never recomputed | Stable history, auditable conversions | RB-14, RB-15 | — |
| DA-12 | Operations that need confirmation return `409` with code and data; the client repeats with `confirm=true` | Freedom with safety (warn, not block) | RF-09.3 – RF-09.5, UC-06 | — |
| DA-13 | Errors as RFC 9457 problem details with stable codes; generic codes for authentication failures | Translated messages, no information leak | RNF-10, RF-01.4, RF-20.1 | — |
| DA-14 | API types generated from the OpenAPI schema in CI, not committed; a breaking API change fails the frontend type check | Contract between backend and frontend work | Constitution (coding standards) | — |
| DA-15 | `Clock` port injected; no direct calls to the system time in domain or application code | Deterministic tests of dates and expiries | RB-16, RB-17, RB-19, RNF-03 | — |
| DA-16 | Recurring entries generated on the first access in a month, idempotent per series and month | No background job needed for recurrence | RF-07.2, RB-16, UC-05 | — |
| DA-17 | Retirement math in `Decimal` (28 digits); goal solved by bisection on the monotonic projection | Exact, fast (< 500 ms) and testable | RB-25 – RB-28, RNF-01 | — |
| DA-18 | Login throttling by e-mail hash; dummy password verification for unknown e-mails | Brute force and user enumeration | RNF-03, RF-01.4, SEC-04 | — |
| DA-19 | Traceability report in CI: every clause of an implemented spec needs a test named after it | Spec as source of truth | Method (SDD), RNF-09 | — |

## 2. Context

```mermaid
flowchart LR
    user([User<br/>browser])
    subgraph fa [Finance Admin]
        web[Web app<br/>React SPA]
        api[API<br/>FastAPI]
        db[(PostgreSQL)]
    end
    bcb[[Central Bank of Brazil<br/>PTAX and Focus APIs]]
    mail[[E-mail provider<br/>SMTP]]

    user -->|HTTPS| web
    web -->|JSON over HTTPS| api
    api --> db
    api -->|exchange rates, inflation expectations| bcb
    api -->|password reset links| mail
```

| External system | Used for | Failure behavior |
|-----------------|----------|------------------|
| Central Bank PTAX | Exchange rates (RB-14) | Record saved with pending rate, retried hourly (RB-15) |
| Central Bank Focus | Inflation expectation for the Brazil scenario (RB-30) | Fallback chain of RB-30 |
| SMTP provider | Password reset e-mails (RF-20) | Request accepted; error logged; same confirmation message shown |

## 3. Containers

| Container | Technology | Responsibility |
|-----------|------------|----------------|
| Web app | React, TypeScript, Vite, Tailwind, Recharts, TanStack Query, react-i18next | Screens, charts, translations, theme; no business rules; built into static files served by the API from the same origin ([ADR-0009](adr/0009-deployment.md)) |
| API | Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic | Business rules, persistence, job endpoints, external integrations |
| Database | PostgreSQL 16 | Records, sessions, exchange-rate cache |
| Scheduler | Scheduled GitHub Actions workflow calling the token-protected `POST /api/internal/jobs/{job}`; PostgreSQL advisory lock per job ([ADR-0007](adr/0007-central-bank-data.md)) | Pending-rate retries (RB-15), Focus refresh, expired-session cleanup |

## 4. Backend modules

The API is a **modular monolith**: one deployable, split into modules that follow the
domain model. A module only uses another module through its application services.

| Module | Domain classes | Requirements |
|--------|----------------|--------------|
| `identity` | User, Workspace, session, password reset | RF-01, RF-17, RF-19, RF-20, RF-21 |
| `categories` | Category | RF-02, RF-03, RF-04 |
| `ledger` | Entry, RecurringSeries | RF-05, RF-06, RF-07 |
| `investments` | Asset, InvestmentMovement, AssetValuation | RF-08 – RF-11 |
| `liabilities` | Liability, LiabilityPayment, LiabilityBalanceSnapshot | RF-18 |
| `planning` | Budget, Goal, RetirementScenario | RF-22, RF-23, RF-24 |
| `fx` | ExchangeRate, EconomicScenario, Money | RF-13, RB-14, RB-15, RB-30 |
| `reporting` | Read models: cash balance, net worth, dashboard, savings rate | RF-12, RF-14, RF-15, RF-16 |

### Layers inside each module

```mermaid
flowchart TB
    api[api<br/>FastAPI routers, request/response schemas]
    app[application<br/>use cases, transactions, authorization]
    dom[domain<br/>entities, value objects, rules, ports]
    infra[infrastructure<br/>SQLAlchemy repositories, BCB clients, SMTP]
    api --> app --> dom
    infra -. implements ports .-> dom
    app --> infra
```

**Dependency rule:** `domain` imports nothing from the other layers or from frameworks
(no FastAPI, SQLAlchemy or HTTP). Business rules (RB-xx) live only in `domain`.
`application` orchestrates a use case inside one database transaction and checks that
the workspace in the session owns the records. `infrastructure` implements the ports
declared by `domain` (repositories, exchange-rate provider, clock, mailer).

### Source layout

```text
src/backend/
  app/
    main.py                 # FastAPI app factory, middleware, routers
    config.py               # settings from environment variables
    shared/                 # Money, Period, errors, clock, logging
    <module>/
      domain/
      application/
      infrastructure/
      api/
  migrations/               # Alembic
  tests/
    unit/                   # domain rules, no I/O
    integration/            # API + PostgreSQL
src/frontend/
  src/
    app/                    # routing, providers, layout, theme
    features/<module>/      # screens and components per backend module
    shared/                 # API client, money formatting, period selector
    i18n/                   # en-US.json, pt-BR.json
tests/e2e/                  # Playwright
```

## 5. API conventions

| Topic | Convention |
|-------|------------|
| Style | REST over JSON, prefix `/api/v1`, OpenAPI generated by FastAPI |
| Money | `{"amount": "1234.56", "currency": "BRL"}` — decimal string, never a JSON number |
| Rates and percentages | Decimal strings (`"0.1000"` = 10%) |
| Dates | ISO 8601 (`2026-12-31`); months as `2026-12` |
| Identifiers | UUID v4 |
| Errors | RFC 9457 problem details with a stable `code` (e.g. `contribution.above_available`) and per-field `errors`; the frontend translates codes |
| Confirmation flows | Operations that need confirmation (RF-09.3) return `409` with code and data; the client repeats with `confirm=true` |
| Pagination | `?limit=&cursor=` on lists |
| Authentication | Same-origin session cookie (`HttpOnly`, `Secure`, `SameSite=Lax`) plus `X-CSRF-Token` header on state-changing requests; internal job endpoints use a bearer token |
| Client types | TypeScript types generated from the OpenAPI schema |

## 6. Critical flow: contribution above the available amount

```mermaid
sequenceDiagram
    actor U as User
    participant W as Web app
    participant A as API (investments)
    participant F as fx module
    participant R as reporting module
    participant D as PostgreSQL

    U->>W: Contribute 5,000 USD to asset
    W->>A: POST /assets/{id}/contributions
    A->>F: convert(5,000 USD, date) RB-14
    F->>D: cached PTAX rate?
    D-->>F: rate
    A->>R: availableToInvest(workspace) RB-08
    R->>D: aggregate records up to today
    D-->>R: cash balance
    A-->>W: 409 contribution.above_available (available, resulting balance)
    W-->>U: Warning with amounts RF-09.3
    U->>W: Confirm
    W->>A: POST ... confirm=true
    A->>D: insert movement + valuation (one transaction) RB-09
    A-->>W: 201 Created
```

## 7. Cross-cutting concerns

| Concern | Approach |
|---------|----------|
| Data isolation | `workspace_id` on every table and every repository call; integration test tries cross-workspace access on each endpoint |
| Transactions | One transaction per use case; movements and valuations written together |
| Time | `Clock` port injected; "today" and "current month" are testable |
| Configuration | Environment variables read by `pydantic-settings`; `.env.example` documents them; no secrets in the repository |
| Logging and metrics | Structured JSON logs with request ID, health/readiness endpoints, Prometheus metrics (RNF-07) — details in slice S13 |
| Internationalization | UI strings in JSON files; backend sends codes, never sentences; money and dates formatted with `Intl` in the browser |
| Security | See [03-security.md](03-security.md) |
| Testing | See [03-testing-strategy.md](03-testing-strategy.md) |

## 8. Pending verifications

| Item | When |
|------|------|
| Confirm that the Focus API publishes the IPC-Fipe expectation (RB-30); the network of the development environment must allow the Central Bank hosts | Slice S16 |
| Validate current free-tier limits of the hosting options ([ADR-0009](adr/0009-deployment.md)) | Before the first deployment |
