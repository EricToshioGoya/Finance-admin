# Spec: S3 — Income and expense entries

- **ID prefix:** clause IDs of the catalog (`docs/02-requirements.md`)
- **Status:** Implemented
- **Related issues:** #38 (slice); tasks in `.specify/tasks/s3-entries.md`

## Context

Income and expense entries are the core records of the personal mode: they feed the cash
balance (S5), budgets (S14), the dashboard (S10) and every chart. This slice lets the user
register, edit, delete and list entries classified by the categories of S2 (UC-05 in
`docs/02-use-cases.md`). It also replaces the fake record provider used in the S2 tests with the
real one, so deleting a category with entries and moving its entries use real data
(RF-04.2, RF-04.3).

## Requirements (EARS)

Clauses are owned by the catalog; this table copies them for reference. When the two differ,
the catalog wins.

### Functional

| ID | Requirement |
|----|-------------|
| RF-05.1 | WHEN the user registers an income entry with amount, currency, date, income source and optional description, the system SHALL persist it and update the cash balance. |
| RF-05.2 | WHEN the user edits an income entry, the system SHALL persist the change and recompute the affected balances. |
| RF-05.3 | WHEN the user deletes an income entry, the system SHALL remove it and recompute the affected balances. |
| RF-05.4 | IF an income entry violates RB-01 or RB-02, or uses an archived source, THEN the system SHALL reject it and indicate the invalid field. |
| RF-05.5 | WHEN the user lists income entries, the system SHALL show the entries of the selected period ordered by date, newest first. |
| RF-05.6 | WHEN an income entry has a date later than today, the system SHALL accept it and show it as scheduled (RB-17). |
| RF-06.1 | WHEN the user registers an expense entry with amount, currency, date, expense category and optional description, the system SHALL persist it and update the cash balance. |
| RF-06.2 | WHEN the user edits an expense entry, the system SHALL persist the change and recompute the affected balances. |
| RF-06.3 | WHEN the user deletes an expense entry, the system SHALL remove it and recompute the affected balances. |
| RF-06.4 | IF an expense entry violates RB-01 or RB-02, or uses an archived category, THEN the system SHALL reject it and indicate the invalid field. |
| RF-06.5 | WHEN the user lists expense entries, the system SHALL show the entries of the selected period ordered by date, newest first. |
| RF-06.6 | WHEN an expense entry has a date later than today, the system SHALL accept it and show it as scheduled (RB-17). |

### Business rules

| ID | Rule (summary) |
|----|----------------|
| RB-01 | Entry amounts are greater than zero and have at most 2 decimal places. |
| RB-02 | Every amount has a currency among BRL, USD and EUR. |
| RB-03 | A user accesses only the records of their own workspace (entries of another workspace are reported as not found). |
| RB-05 | An archived category cannot be chosen for new records; existing records keep it. |
| RB-17 | Records may have any date, including future dates. A record dated after today is *scheduled*: it counts in period totals of its period, and in the cash balance only from its date onward. |

### Non-functional

| ID | Requirement (summary) |
|----|-----------------------|
| RNF-02 | Money uses exact decimal arithmetic, never binary floating point; amounts are stored with 2 decimal places. |

### Decisions of this slice

Approved by the product owner:

- **Pagination by cursor.** Lists are ordered by date, newest first, then by identifier
  (newest first) to break ties. The cursor is opaque and encodes the last `(date, id)` returned;
  the order stays stable when entries are added between pages.
- **Currency per entry from S3.** An entry may use BRL, USD or EUR, independent of the workspace
  base currency (RB-02). S3 stores the amount in its own currency and converts nothing: totals
  are reported per currency. The applied exchange rate and rate status (RB-14, RB-15) come with
  S8 (#42).
- **Filters of the first version:** period (a month or a range of months, defaulting to the
  current month, RF-16.1), kind (income or expense) and category.

Also approved by the product owner, after review of this spec:

- The kind of an entry (income or expense) cannot change after creation; the user deletes it
  and registers a new one. The category must match the kind: income source for income,
  expense category for expense (domain model, association 9).
- An edit may keep an entry's archived category; changing an entry to an archived category is
  rejected (RB-05).
- The description is optional, trimmed, and has at most 200 characters.
- "Today" for RB-17 is the date given by the injected `Clock`; `scheduled` is derived from the
  date and never stored.
- The cash balance does not exist until S5 (#40). In S3, "update the cash balance" and
  "recompute the affected balances" (RF-05.1 – RF-05.3, RF-06.1 – RF-06.3) are verified by the
  persisted change being visible in the list; S5 computes the balance from the stored entries
  (RB-07) and adds its own tests to these clauses.
- Recurring entries (RF-07) are S4 (#39); S3 entries have no series.

## Out of scope

- Recurring entries and their generation (RF-07, RB-16) — S4.
- Cash balance and opening balance (RF-08, RB-07) — S5.
- Exchange rates, conversion to the base currency and pending rates (RF-12, RF-13, RB-14,
  RB-15) — S8.
- Period selector shared across screens (RF-16) and the dashboard shortcut of RNF-05 — S10.
- Interest entries generated by liability payments (RB-12) — S7.
- Free tags (#19), attachments and search by text.

## Acceptance tests

Backend tests live in `src/backend/tests/`; `unit/` has no I/O, `integration/` runs against
PostgreSQL. Names are indicative; each clause keeps at least one test with its ID prefix.

| Clause | Test (file::name) |
|--------|-------------------|
| RF-05.1 | `integration/entries/test_entries_api.py::test_rf_05_1_create_income_entry_persists_it` |
| RF-05.2 | `integration/entries/test_entries_api.py::test_rf_05_2_edit_income_entry_persists_change` |
| RF-05.3 | `integration/entries/test_entries_api.py::test_rf_05_3_delete_income_entry_removes_it` |
| RF-05.4 | `unit/entries/test_service.py::test_rf_05_4_archived_income_source_rejected` |
| RF-05.4 | `integration/entries/test_entries_api.py::test_rf_05_4_invalid_income_field_indicated` |
| RF-05.5 | `integration/entries/test_entries_api.py::test_rf_05_5_list_income_of_period_newest_first` |
| RF-05.6 | `unit/entries/test_entry.py::test_rf_05_6_future_income_is_scheduled` |
| RF-06.1 | `integration/entries/test_entries_api.py::test_rf_06_1_create_expense_entry_persists_it` |
| RF-06.2 | `integration/entries/test_entries_api.py::test_rf_06_2_edit_expense_entry_persists_change` |
| RF-06.3 | `integration/entries/test_entries_api.py::test_rf_06_3_delete_expense_entry_removes_it` |
| RF-06.4 | `unit/entries/test_service.py::test_rf_06_4_archived_expense_category_rejected` |
| RF-06.4 | `integration/entries/test_entries_api.py::test_rf_06_4_invalid_expense_field_indicated` |
| RF-06.5 | `integration/entries/test_entries_api.py::test_rf_06_5_list_expenses_of_period_newest_first` |
| RF-06.6 | `unit/entries/test_entry.py::test_rf_06_6_future_expense_is_scheduled` |
| RB-01 | `unit/entries/test_entry.py::test_rb_01_amount_positive_with_2_decimals` |
| RB-02 | `unit/entries/test_entry.py::test_rb_02_currency_among_brl_usd_eur` |
| RB-03 | `integration/entries/test_entries_api.py::test_rb_03_other_workspace_entry_not_found` |
| RB-05 | `unit/entries/test_service.py::test_rb_05_edit_keeps_archived_category` |
| RB-17 | `unit/entries/test_entry.py::test_rb_17_scheduled_only_after_today` |
| RNF-02 | `unit/entries/test_entry.py::test_rnf_02_amount_is_decimal_never_float` |
| RF-04.2 | `integration/categories/test_category_usage.py::test_rf_04_2_delete_category_with_entries_refused` |
| RF-04.3 | `integration/categories/test_category_usage.py::test_rf_04_3_move_entries_reassigns_all` |

The entries screen adds Vitest tests with the clause IDs, and the end-to-end flow creates,
edits and deletes an entry.
