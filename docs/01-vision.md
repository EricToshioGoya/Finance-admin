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

## 5. Target audience and user profiles

**Primary audience:** individuals in Brazil with regular income who invest or
want to start investing, and who value a simple interface over feature overload.

**Secondary stakeholder:** technical reviewers (recruiters, engineers) evaluating
the project as a portfolio piece.

### P1 — Ana, the young professional investor

- **Profile:** 27, software engineer; salary plus small dividend income.
- **Goal:** know exactly how much she can invest each month and see her net worth grow.
- **Pain:** uses three apps and a spreadsheet; numbers never match.

### P2 — Carlos, the multi-income earner

- **Profile:** 45, manager; salary, rental income and dividends; part of his assets in USD.
- **Goal:** a consolidated view of income sources and total net worth in BRL.
- **Pain:** converts foreign-currency values by hand; information is scattered.

### P3 — Júlia, the beginner

- **Profile:** 23, first job; does not invest yet.
- **Goal:** understand where her money goes and start investing what is left.
- **Pain:** finance apps overwhelm her with information and features.

### P4 — Reviewer (secondary stakeholder)

- **Profile:** technical recruiter or engineer assessing the repository.
- **Goal:** judge engineering quality within minutes.
- **Needs:** clear README, live demo, traceable specs, tests and decisions.

### Profiles × alpha modules

| Module | P1 Ana | P2 Carlos | P3 Júlia | P4 Reviewer |
|--------|:------:|:---------:|:--------:|:-----------:|
| Income | ● | ● | ● | |
| Expenses | ● | ● | ● | |
| Categories | ○ | ○ | ● | |
| Investments | ● | ● | ○ | |
| Net worth | ● | ● | ○ | |
| Multi-currency | | ● | | |
| Dashboard | ● | ● | ● | ● |
| Docs, demo, CI | | | | ● |

● primary use · ○ occasional use
