# Conventions

Explicit rules that keep the project traceable and reviewable.

## Branches

- `main` — always green, protected; changes arrive only through pull requests.
- `feature/<issue-id>-<short-description>` — new behavior (e.g. `feature/12-income-entries`).
- `fix/<issue-id>-<short-description>` — bug fixes.
- `docs/<issue-id>-<short-description>` — documentation-only changes.

## Commits

[Conventional Commits](https://www.conventionalcommits.org/), imperative mood, short subject (≤ 72 chars):

```text
<type>(<scope>): <subject>

<optional body explaining why>

Refs #<issue-id>
```

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`.
Scopes: `backend`, `frontend`, `spec`, `docs`, `infra`.

## Issues

- One issue per deliverable unit of work.
- Every issue has: context, **acceptance criteria** (checklist) and, when applicable,
  the spec clause IDs it implements (e.g. `REQ-INC-003`).
- Labels: `phase-0` … `phase-4`, `type:feature`, `type:docs`, `type:bug`, `type:chore`, `idea`.

## Ideas

- New ideas are issues labeled `idea` with: problem, proposal and suggested priority.
- Ideas are never implemented directly. Once approved, the idea is assigned a release in
  [roadmap.md](roadmap.md) and follows the normal workflow (spec → plan → tasks → branch → PR).
- Ideas are not kept in long-lived branches.

## Kanban

GitHub Projects board with columns **Ideas → Todo → In Progress → In Review → Done**.
Issues and PRs are added automatically; closed items move to **Done**.

## Pull requests

- Small and focused: one issue per PR whenever possible.
- Body links the issue (`Closes #N`) and lists the spec clauses covered.
- Spec and code change in the same PR.
- CI must pass before merge.

## Definition of Done

A task is done when:

- [ ] Acceptance criteria of the issue are met.
- [ ] Every new or changed `SHALL` clause has at least one test referencing its ID.
- [ ] Spec, docs and code are consistent.
- [ ] CI is green.
- [ ] The PR was reviewed and merged.

## Architecture decisions

Important choices become a one-page ADR in `docs/adr/` using the
[template](adr/0000-template.md).
