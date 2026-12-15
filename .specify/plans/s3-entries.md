# Plan: S3 — Income and expense entries

- **Spec:** `.specify/specs/s3-entries.md`
- **Status:** Implemented

## Approach

A new `entries` module of the modular monolith ([ADR-0001](../../docs/adr/0001-modular-monolith.md)),
with the same four layers as `identity` and `categories`. It uses `categories` only through
`categories/application` (constitution rule 10).

| Layer | Content |
|-------|---------|
| `entries/domain` | `EntryKind` (`income`, `expense`) and the matching `CategoryKind`; `Entry` (`create`, `edit`, `is_scheduled(today)`); rules RB-01 (amount > 0, at most 2 decimals), RB-02 (`Currency`), description (trimmed, 1–200 characters or none); `Period` (first month, last month); port `EntryRepository`; typed errors `entries.*` |
| `entries/application` | `EntryService`: `create`, `update`, `delete`, `get`, `list`; one transaction each, always scoped by the `workspace_id` of the session (RB-03); category checks through `CategoryService.ensure_usable_for_new_record`; `EntryCategoryUsage`, the real `CategoryUsage` (RF-04.2, RF-04.3) |
| `entries/infrastructure` | SQLAlchemy model and repository; keyset pagination; migration |
| `entries/api` | Router `/api/v1/entries`; `Current` dependency of `identity/api` (session and CSRF) |

### Main flows

- **Create (RF-05.1, RF-06.1, RF-05.4, RF-06.4):** validate amount, currency, date and
  description in the domain → category must exist in the workspace, be active and match the
  kind (`ensure_usable_for_new_record`, field `categoryId`) → persist.
- **Edit (RF-05.2, RF-06.2, RB-05):** partial update of amount, currency, date, category and
  description; the kind cannot change (not accepted in the body). A new category goes through
  `ensure_usable_for_new_record`; keeping the current one, even if archived, is allowed.
- **Delete (RF-05.3, RF-06.3):** hard delete; another workspace's entry is `entries.not_found`.
- **List (RF-05.5, RF-06.5):** filters `from`/`to` (months `YYYY-MM`, default the current month of
  the `Clock`, at most 24 months), `kind`, `categoryId`; order `date DESC, id DESC`; keyset cursor
  (opaque base64url of the last `date` and `id`); page size 50 (max 200). The answer also carries
  the period totals per kind and currency (no conversion until S8), computed over the whole
  period, not the page.
- **Scheduled (RF-05.6, RF-06.6, RB-17):** `scheduled = date > today`, with today from the
  injected `Clock`; derived in every answer, never stored.

### Linked records (RF-04.2, RF-04.3)

`CategoriesConfig.usages` changes from ready instances to factories that receive the request's
database session (`Callable[[DbSession], CategoryUsage]`), because a usage needs the same
transaction as the category operation. The app factory registers `EntryCategoryUsage`:

- `count_linked`: number of entries of the category in the workspace;
- `reassign`: one `UPDATE entries SET category_id = target` scoped by workspace and source.

The S2 integration tests keep their fake usage through the new factory form.

## Data model changes

Table `entries` (migration with upgrade and downgrade):

| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `workspace_id` | UUID FK `workspaces` `ON DELETE CASCADE` | RB-03 scope of every query |
| `kind` | `VARCHAR(16)` | `income` or `expense`; check constraint |
| `category_id` | UUID FK `categories` `ON DELETE RESTRICT` | a category with entries cannot vanish (RF-04.2) |
| `amount` | `NUMERIC(18,2)` | check `amount > 0` (RB-01, RNF-02) |
| `currency` | `CHAR(3)` | check in BRL, USD, EUR (RB-02) |
| `date` | `DATE` | any date (RB-17) |
| `description` | `VARCHAR(200)` nullable | |
| `created_at`, `updated_at` | timestamptz | |

Indexes: `(workspace_id, date DESC, id DESC)` for the list and the cursor;
`(workspace_id, category_id)` for the usage checks.

## API contract

Money uses the shared shape `{"amount": "<decimal string>", "currency": "BRL|USD|EUR"}`; a JSON
number for `amount` is rejected (ADR-0004).

| Method | Path | Request | Response | Clauses |
|--------|------|---------|----------|---------|
| GET | `/api/v1/entries` | query `from`, `to`, `kind`, `categoryId`, `cursor`, `limit` | 200 `{items: EntryOut[], nextCursor, totals: [{kind, amount: Money}]}` | RF-05.5, RF-06.5, RB-17 |
| POST | `/api/v1/entries` | `{kind, amount: Money, date, categoryId, description?}` | 201 `EntryOut` | RF-05.1, RF-05.4, RF-06.1, RF-06.4, RB-01, RB-02, RB-05 |
| GET | `/api/v1/entries/{id}` | — | 200 `EntryOut` | RB-03 |
| PATCH | `/api/v1/entries/{id}` | any of `amount`, `date`, `categoryId`, `description` (`null` clears the description only) | 200 `EntryOut` | RF-05.2, RF-06.2, RB-05 |
| DELETE | `/api/v1/entries/{id}` | — | 204 | RF-05.3, RF-06.3 |

`EntryOut`: `{id, kind, amount: Money, date, categoryId, description, scheduled}`.

Errors (problem details, field in `errors`): `entries.not_found` (404),
`entries.amount_invalid` (422, `amount`), `entries.description_invalid` (422, `description`),
`entries.period_invalid` (422), `entries.cursor_invalid` (422), and the categories codes
`categories.not_found`, `categories.archived`, `categories.kind_mismatch` on `categoryId`.

## UI changes

- New screen **Entries** (`/entries`, item in the main navigation): tabs Income | Expenses; month
  range (two `month` inputs, default the current month); category filter; list with date,
  category badge (S2 appearance), description, amount formatted with `Intl` in its own currency,
  and a "Scheduled" tag for future dates; "Load more" for the next cursor page; period totals per
  currency above the list.
- Form in a dialog (create and edit): amount (text, parsed per locale into a decimal string,
  no float), currency (default the workspace base currency), date (default today), category
  (active categories of the kind; on edit, also the current one if archived), description.
- Delete asks for confirmation.
- Every text in `pt-BR.json` and `en-US.json`; error codes translated.

## Risks and open questions

- Totals in several currencies may look odd until S8 converts them; the screen shows one line
  per currency.
- The 24-month cap on the period limits the cost of totals; S10 may revisit it with the shared
  period selector (RF-16).
