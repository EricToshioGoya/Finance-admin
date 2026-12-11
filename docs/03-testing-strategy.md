# 03 — Testing and Quality Strategy

Every `SHALL` clause in [02-requirements.md](02-requirements.md) becomes at least one automated
test, and every business rule (RB) is enforced and tested in the domain layer. CI blocks any
merge that breaks a gate.

## 1. Test levels

| Level | Scope | Tools | Runs |
|-------|-------|-------|------|
| Unit (domain) | Business rules, value objects, calculations — no I/O | pytest, Hypothesis | Every push |
| Integration (API) | Endpoints, persistence, workspace isolation, error codes | pytest, httpx, PostgreSQL service container | Every push |
| Contract | OpenAPI schema stable; generated TypeScript types compile | FastAPI schema export, `tsc` | Every push |
| Frontend unit | Components, money/date formatting, i18n rendering | Vitest, Testing Library | Every push |
| End to end | Critical user flows in a real browser | Playwright | Every PR to `main` |
| Performance | p95 of main actions with 24 months / 1,000 records (RNF-01) | Locust | Before each release (#46) |
| Accessibility | WCAG 2.1 AA contrast and roles in both themes (RNF-05) | axe-core in Playwright | Every PR to `main` |

Target shape: many fast unit tests, fewer integration tests, a handful of end-to-end flows.

## 2. Traceability convention

Test names start with the clause ID in snake case:

```python
def test_rf_09_3_contribution_above_available_requires_confirmation(): ...
def test_rb_07_cash_balance_excludes_pending_rates(): ...
```

A script (`scripts/traceability.py`) parses the catalog and the test suites and publishes a
report in CI: every `SHALL` clause and RB without a test **fails the build**. The report is also
a portfolio artifact: requirement → test, at a glance.

## 3. Domain test techniques

| Technique | Applied to |
|-----------|------------|
| Example-based tests with hand-computed values | RB-07 cash balance, RB-12 interest entry, RB-16 recurrence dates, RB-21 budget usage |
| Property-based tests (Hypothesis) | `Money` arithmetic never mixes currencies; balance identities; FV = income tax + inflation loss + free spending (RB-26) for any valid input; goal solving is monotonic (RB-28) |
| Boundary tests | Limits of RB-29, end-of-month day clamping (RB-16), contribution exactly equal to available (RF-09.2) |
| Fake ports | Clock, exchange-rate provider, inflation provider, mailer — deterministic and offline |

## 4. Reference scenarios for financial calculations

Expected values computed independently (spreadsheet or a separate reference script) and kept
as fixtures:

| Scenario | Inputs | Expected |
|----------|--------|----------|
| Retirement projection, fixed contributions | R$ 2,000/month, 30 years, return 10%, inflation 4.5%, tax 15%, no adjustment, *P₀* = 0 | FV ≈ R$ 4.13 M; tax ≈ 12.4%; inflation ≈ 64.2%; free ≈ 23.4% |
| Retirement projection, inflation-adjusted | Same, adjustment on | FV ≈ R$ 6.25 M; free ≈ R$ 1.48 M; perpetual income ≈ R$ 4,630/month |
| Goal round trip | Desired income = output of the previous row | Required contribution = R$ 2,000.00 |
| PTAX weekend fallback | Record dated on a Saturday | Rate of the previous Friday |
| USD ↔ EUR cross rate | USD record, EUR base currency | Converted through BRL rates of the date |

## 5. Test data and environments

| Item | Approach |
|------|----------|
| Database | Fresh schema per test session via Alembic; each test in a rolled-back transaction |
| Factories | Builders for workspaces, categories and records with sensible defaults |
| Time | Fixed clock in tests; scheduled entries and month boundaries tested explicitly |
| External services | Never called in automated tests; recorded responses validate adapters |
| Demo data | Seed script with 24 months of realistic records for manual checks and the public demo |

## 6. CI quality gates

All must pass before merge into `main` (RNF-09, constitution rule 5):

| Gate | Tool |
|------|------|
| Markdown lint | markdownlint-cli2 |
| Python lint and format | ruff (including `S` security rules) |
| Python types | mypy `--strict` |
| Architecture boundaries | import-linter (domain imports no framework; modules talk through application layer) |
| Backend tests | pytest with coverage; **domain coverage ≥ 80%** |
| Frontend lint and types | ESLint, `tsc --noEmit` |
| Frontend tests | Vitest |
| i18n keys | Script fails if any key is missing in pt-BR or en-US (RNF-10) |
| Traceability | Every `SHALL` clause and RB has a test (section 2) |
| Security | pip-audit, npm audit, CodeQL ([03-security.md](03-security.md)) |
| End to end | Playwright critical flows (PRs to `main`) |

## 7. Critical end-to-end flows

1. Sign up → default categories exist → log out → log in (`tests/e2e/specs/auth.spec.ts`, `categories.spec.ts`).
2. Register income and expenses → dashboard indicators update.
3. Contribute above the available amount → warning → confirm → cash balance negative.
4. Register a liability → pay with interest → interest expense appears → net worth updates.
5. Retirement projection with Brazil scenario → chart parts sum to the total.
6. Switch language and theme → texts and formats change without reload.

## 8. Definition of Done (testing view)

- [ ] Tests named after the clause IDs they verify.
- [ ] Traceability report green for the slice.
- [ ] No gate in section 6 skipped or disabled.
- [ ] Reviewer checks "does it implement the spec?", not only "is it well written?".
