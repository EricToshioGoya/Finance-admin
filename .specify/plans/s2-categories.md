# Plan: S2 — Categories

- **Spec:** `.specify/specs/s2-categories.md`
- **Status:** Implemented

## Approach

The slice completes the `categories` module of [03-architecture.md](../../docs/03-architecture.md),
started in S1 with the entity and the default categories.

| Layer | Content |
|-------|---------|
| `categories/domain` | `Category` (`rename`, `archive`, `unarchive`, `customize`); `CategoryKind`, `CategoryIcon`, `CategoryColor` (Appendix B tokens); `normalized_name` (RB-04); default appearance in `defaults.py`; port `CategoryRepository`; port `CategoryUsage` for linked records; typed errors `categories.*` |
| `categories/application` | Use cases `ListCategories`, `CreateCategory`, `UpdateCategory`, `ReorderCategories`, `DeleteCategory`, `MoveRecords`, `EnsureUsableForNewRecord`; one transaction each; every call takes the `workspace_id` of the session (RB-03) |
| `categories/infrastructure` | SQLAlchemy repository; migration adding `icon` and `color` |
| `categories/api` | Router `/api/v1/categories`; authentication and CSRF through the `Current` dependency of `identity/api` (same as `jobs`) |

### Linked records (`CategoryUsage`)

Categories own no records. Each module that links records to categories (entries S3, assets S6,
liabilities S7, budgets S14) implements the `CategoryUsage` port, exported by
`categories/application`:

- `count_linked(workspace_id, category_id) -> int`
- `reassign(workspace_id, source_id, target_id) -> int` (number of records moved)

The app factory passes the list of implementations to the categories service
(`CategoriesConfig.usages`). In S2 the list is empty: every category has zero linked records and
moving records moves none. Unit tests use a fake implementation.

### Main flows

- **List (RF-02.5):** all categories of the workspace, ordered by kind (`income_source`,
  `expense_category`, `investment_type`, `liability_type`) and by `position`; archived ones
  included with `archived: true`.
- **Create (RF-02.1, RB-04, RB-24):** validate name (1–40 characters after trimming) → reject if
  another category of the same kind has the same normalized name → `position` = last position of
  the kind + 1, read with `SELECT ... FOR UPDATE` on the categories of the kind → icon and color
  from the request or `tag`/`slate`.
- **Update (RF-02.2, RF-02.3, RF-02.4, RF-02.7, RF-03.2):** partial update of `name`, `icon`,
  `color`, `archived`; renaming re-checks RB-04 excluding the category itself. Records reference
  the category by identifier, so a new name shows on every record.
- **Reorder (RF-02.6, RB-24):** the request carries the full list of identifiers of one kind,
  archived ones included; any missing, extra or repeated identifier is refused; positions become
  0..n−1.
- **Delete (RF-04.1, RF-04.2, RB-05):** lock the category → sum `count_linked` → if > 0 refuse
  with `categories.in_use` → else remove. Positions of the others are not compacted.
- **Move records (RF-04.3, RB-05, RB-06):** target must exist in the workspace, differ from the
  source, have the same kind and be active → call `reassign` of every `CategoryUsage` in one
  transaction → return the total.
- **Ensure usable for new records (RF-02.3, RF-02.4, RB-05):** used by S3 and later: the
  category exists in the workspace, has the expected kind and is not archived.

## Data model changes

One Alembic migration on `categories`:

| Column | Type | Rule |
|--------|------|------|
| `icon` | `VARCHAR(32) NOT NULL` | token of Appendix B |
| `color` | `VARCHAR(16) NOT NULL` | token of Appendix B |

Existing rows are backfilled: a default category whose kind and name match Appendix A (in
either language) gets its Appendix B appearance; any other row gets `tag`/`slate`. The unique
index `(workspace_id, kind, lower(trim(name)))` from S1 stays as the guard against races
(RB-04). Later slices reference `categories.id` with `ON DELETE RESTRICT`, so the database also
refuses to delete a category with records.

## API contract

All routes require a session; POST, PUT, PATCH and DELETE also require `X-CSRF-Token`. JSON
fields are camelCase. A category of another workspace answers `404 categories.not_found`
(RB-03).

**Category body:** `{"id": uuid, "kind": CategoryKind, "name": string, "position": int,
"archived": bool, "icon": CategoryIcon, "color": CategoryColor}`.

`CategoryKind`: `income_source` | `expense_category` | `investment_type` | `liability_type`.
`CategoryIcon` and `CategoryColor`: string enums with the tokens of Appendix B.

| Method | Path | Request | Response | Clauses |
|--------|------|---------|----------|---------|
| GET | `/api/v1/categories` | — | `200 {"items": [Category]}` ordered by kind and position | RF-02.5 |
| POST | `/api/v1/categories` | `name`, `kind`, `icon?`, `color?` | `201 Category`; `409 categories.name_taken`; `422` | RF-02.1, RF-02.7, RB-04, RB-24 |
| PATCH | `/api/v1/categories/{id}` | any of `name`, `icon`, `color`, `archived` | `200 Category`; `404`; `409 categories.name_taken`; `422` | RF-02.2 – RF-02.4, RF-02.7, RF-03.2, RB-04 |
| PUT | `/api/v1/categories/order` | `kind`, `ids` (every category of the kind) | `200 {"items": [Category]}` of that kind; `422 categories.order_mismatch` | RF-02.6, RB-24 |
| DELETE | `/api/v1/categories/{id}` | — | `204`; `404`; `409 categories.in_use` | RF-03.2, RF-04.1, RF-04.2, RB-05 |
| POST | `/api/v1/categories/{id}/move-records` | `targetId` | `200 {"moved": int}`; `404`; `422 categories.kind_mismatch`, `categories.same_category`, `categories.archived` | RF-04.3, RB-05, RB-06 |

**Errors:** RFC 9457 with `code` and optional `errors` (field → code), as in S1.

| Code | Status | Field |
|------|--------|-------|
| `categories.name_invalid` | 422 | `name` |
| `categories.name_taken` | 409 | `name` |
| `categories.not_found` | 404 | — (`targetId` when the target is missing) |
| `categories.in_use` | 409 | — |
| `categories.order_mismatch` | 422 | `ids` |
| `categories.kind_mismatch` | 422 | `targetId` |
| `categories.same_category` | 422 | `targetId` |
| `categories.archived` | 422 | `targetId` (later slices: the category field of the record) |

Schema violations (unknown kind, icon or color token, `null` in PATCH) use `request.invalid`
with `validation.<type>` per field. A `PATCH` with an empty body returns the category unchanged.

On `categories.in_use` the frontend offers the two ways out of RF-04.2: archive (PATCH
`archived: true`) or move the records (POST `move-records`).

**Contract changes:** the contract above is published in the OpenAPI schema by #84. Any later
change is announced to the frontend task (#85) before it is merged.

## UI changes

Built by #85 (frontend), not by the backend tasks.

| Screen | Content |
|--------|---------|
| Categories | Four groups by kind in the user's order; archived ones indicated; create, rename, choose icon and color from the palette, reorder, archive, unarchive, delete; on `categories.in_use`, offer archive or move records to another active category of the same kind |

Every string comes from `en-US.json` and `pt-BR.json`; error codes map to translated messages
next to the field (RNF-05); icon and color tokens map to components that meet WCAG 2.1 AA.

## Execution order

| # | Task | Depends on |
|---|------|------------|
| 1 | Spec, plan, tasks and palette (#82) | — |
| 2 | Categories domain rules (#83) | 1 |
| 3 | Categories persistence and API (#84) | 2 |
| 4 | Categories screen (#85) | 3 (can start from the contract above) |
| 5 | End-to-end default categories and slice closure (#86) | 4 |

## Risks and open questions

- **RF-04.2 and RF-04.3 without records:** verified with fakes until S3; S3 must add its
  `CategoryUsage` and an integration test that deletes and moves a category with entries.
- **Concurrent delete and new record:** the `ON DELETE RESTRICT` foreign key of later slices
  turns a race into `categories.in_use`.
- **Name normalization:** Python and PostgreSQL lowercase a few Unicode characters differently;
  the unique index is the final guard and its violation maps to `categories.name_taken`.
