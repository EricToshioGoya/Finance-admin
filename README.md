# Finance Admin

Web application for personal finance management: track monthly income, expenses
and investments, and follow your net worth through clean, dynamic charts.

> **Status:** Phase 3 — architecture and decisions. No runnable code yet.

## Goal

Give a person a single, uncluttered place to answer three questions every month:

1. **How much did I earn, and from where?** (salary, rent, dividends, …)
2. **How much did I spend, and on what?** (taxes, food, leisure, …)
3. **How much is left to invest, where did I invest it, and how is my net worth evolving?**

The alpha covers the **Personal** mode. A **Business** mode is planned; the
architecture is designed for both from day one.

## Alpha scope (summary)

| Module      | Description                                                              |
|-------------|--------------------------------------------------------------------------|
| Income      | Monthly entries by source, with recurrence                               |
| Expenses    | Monthly entries by category, with recurrence                             |
| Investments | Assets, contributions guided by the available balance, redemptions, current value |
| Budgets     | Editable monthly limit per expense category, with alerts                 |
| Goals       | Editable targets and deadlines, progress from linked assets              |
| Retirement  | Projection and goal planner net of inflation and tax; BR (SP) and US scenarios |
| Net worth   | Cash balance + current value of assets − liabilities, with history       |
| Liabilities | Loans and financing: outstanding balance and payments                    |
| Dashboard   | Income, expenses, investments and net worth charts; savings rate         |
| Categories  | Fully user-editable (create, rename, archive, reorder, icon and color)   |
| Currencies  | BRL, USD, EUR (consolidated using the Central Bank of Brazil PTAX rate)  |
| Languages   | Portuguese 🇧🇷 / English 🇺🇸 switch                                        |
| Theme       | Light / dark mode                                                        |

Full requirements: [`docs/`](docs/README.md). Releases and idea backlog: [`docs/roadmap.md`](docs/roadmap.md).

## Planned stack

- **Backend:** Python 3.12 · FastAPI · SQLAlchemy 2.0 · Alembic · PostgreSQL 16
- **Frontend:** React · TypeScript · Vite · Tailwind · Recharts · react-i18next
- **Quality:** pytest · Vitest · Playwright · GitHub Actions
- **Infra:** Docker Compose

Architecture: [`docs/03-architecture.md`](docs/03-architecture.md). Decisions: [`docs/adr/`](docs/adr/README.md).

## How to run

_Placeholder — instructions will be added with the first implementation slice (S1)._

## Repository layout

```text
.specify/      Spec-Driven Development artifacts: specs, plans, tasks, templates
docs/          Vision, requirements, architecture, ADRs, security, testing strategy
src/backend/   FastAPI application
src/frontend/  React application
tests/         Integration and end-to-end tests
CLAUDE.md      Project constitution: mandatory workflow and non-negotiable rules
```

## Development process

This project follows **Spec-Driven Development (SDD)**:
constitution → spec (EARS) → plan → tasks → implement → verify.
See [`docs/conventions.md`](docs/conventions.md) and [`CLAUDE.md`](CLAUDE.md).

| Phase | Deliverables                                                       | Status      |
|-------|--------------------------------------------------------------------|-------------|
| 0     | Repository setup, constitution, conventions, CI                    | Done        |
| 1     | Problem and context: vision, audience, scope, benchmark            | Done        |
| 2     | Requirements (EARS), glossary, use cases, domain model             | Done (use cases pending) |
| 3     | Architecture, ADRs, security (SSDLC), testing strategy             | In review   |
| 4     | Implementation in vertical slices (S1–S9), deploy                  | Planned     |
