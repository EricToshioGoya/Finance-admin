# 01 — Vision and Context

Phase 1 deliverable: vision, problem, audience, scope, benchmark and main flow.

## 1. Product vision

For people who earn from more than one source and want to grow their wealth,
**Finance Admin** is a web application that turns monthly income, expenses and
investments into a clear answer to two questions: *how much can I invest this
month?* and *how is my net worth evolving?*

Unlike expense trackers, which stop at spending, and portfolio trackers, which
start at investing, Finance Admin connects the whole monthly cycle —
**earn → spend → invest → accumulate** — in a clean, uncluttered interface.

## 2. Problem statement

Today, a person who earns, spends and invests spreads this information across a
bank app, a spending app, a broker or portfolio app, and often a spreadsheet.

| Pain | Consequence |
|------|-------------|
| No single answer to "how much can I invest this month?" | Investment decisions based on guesswork |
| Expense apps ignore investments; investment apps ignore cash flow | The monthly cycle is never seen as a whole |
| Net worth must be computed by hand | Little visibility of long-term progress |
| Spreadsheets break and require maintenance | Data loss, formula errors, poor charts |
| Cluttered interfaces with too much information | The user gives up tracking |
| Income or assets in USD/EUR are not consolidated | Distorted view of total wealth |

## 3. Success criteria for the alpha

| ID | Criterion | Target |
|----|-----------|--------|
| SC-1 | A new user signs up and records a full month (income, expenses, one investment) | ≤ 10 minutes |
| SC-2 | Available-to-invest amount and net worth match hand-calculated reference scenarios | 100% of scenarios |
| SC-3 | Dashboard response time with 24 months of data (~1,000 entries) | p95 < 2 s |
| SC-4 | Automated tests: every `SHALL` clause covered; domain coverage | 100% of clauses; ≥ 80% |
| SC-5 | Reviewer can run the system locally with one command | `docker compose up` |
| SC-6 | Public deployment with a demo account and README with screenshots | Available |
| SC-7 | Every screen available in pt-BR and en-US | 100% of UI strings |

## 4. Constraints

| Type | Constraint |
|------|------------|
| Team | Solo developer working with a coding agent |
| Stack | Python/FastAPI, PostgreSQL, React/TypeScript (approved; formalized as ADRs in Phase 3) |
| Cost | No paid APIs; exchange rates from the Central Bank of Brazil PTAX (public API) |
| Hosting | Free tier — to be confirmed in Phase 3 |
| Compliance | LGPD: personal financial data; collect only what the features require |
| Timeline | No fixed deadline; delivery by phases with review at the end of each |
