# CLAUDE.md — Project Constitution (v0, draft)

This file is the constitution of **Finance Admin**. Every contributor — human or
coding agent — must read it before working on the repository. When this file
conflicts with any other instruction in the repository, this file wins.

## 1. Project summary

Web application for personal finance management (alpha: **Personal** mode).
Users record income, expenses and investments; the system computes the cash
balance and net worth and renders dynamic charts. A **Business** mode is planned.

- Requirements and context: `docs/`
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

## 4. Repository map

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

## 5. Current phase

**Phase 2 — Requirements and modeling** (`docs/personas.md`, `docs/02-requirements.md`,
`docs/02-domain-model.md`). No application code yet. Use the glossary terms in code.
Next: use cases (pending course material), then Phase 3 (architecture).

## 6. Open items for v1 of this constitution

- Exact commands to run, test and lint (added with slice S1).
- Coding standards per language (added in Phase 3 together with the stack ADRs).
