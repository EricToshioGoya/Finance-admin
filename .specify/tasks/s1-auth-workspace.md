# Tasks: S1 — Authentication and workspace

- **Plan:** `.specify/plans/s1-auth-workspace.md`
- **Slice issue:** #36

Each task becomes one GitHub issue (sub-issue of #36) and one PR on
`feature/<issue-id>-<short-description>` (`docs/` for task 1).

| # | Task | Clauses | Issue | Status |
|---|------|---------|-------|--------|
| 1 | Spec, plan and tasks | All of the spec | #56 | In review |
| 2 | Backend foundation: project, settings, `shared/`, security headers, Alembic, `docker compose`, CI gates | — | #57 | Todo |
| 3 | Identity domain: entities, value objects, ports, rules, default categories, unit tests | RF-01.1, RF-01.2, RF-01.4, RF-03.1, RF-20.1 – RF-20.3, RF-21.2, RB-03, RB-19, RB-20, RNF-03 | #58 | Todo |
| 4 | Identity persistence and API: migrations, repositories, endpoints, CSRF, throttling, session cleanup job, integration tests | RF-01.1 – RF-01.5, RF-03.1, RF-17.5, RF-20.1 – RF-20.3, RF-21.2, RB-03, RB-19, RB-20, RNF-03 | #59 | Todo |
| 5 | Frontend foundation: Vite, React, Tailwind, i18n, generated API types, CI gates | RNF-10 | #60 | Todo |
| 6 | Authentication screens and authenticated shell | RF-01.1 – RF-01.5, RF-17.4, RF-20.1 – RF-20.3 | #61 | Todo |
| 7 | Traceability report, Playwright flow 1, commands in `CLAUDE.md` | All of the spec (verification) | #62 | Todo |
