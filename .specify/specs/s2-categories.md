# Spec: S2 — Categories

- **ID prefix:** clause IDs of the catalog (`docs/02-requirements.md`)
- **Status:** Implemented
- **Related issues:** #37 (slice), #82 – #86 (tasks)

## Context

Every income, expense, asset and liability is classified by a category of the matching kind.
S1 creates the default categories with the workspace (RF-03.1); this slice lets the user manage
them freely: create, rename, reorder, choose icon and color, archive, unarchive, delete and move
records between categories (UC-04 in `docs/02-use-cases.md`). Records arrive from S3 onwards, so
this slice defines the extension point that later modules use to report and move their records.

## Requirements (EARS)

Clauses are owned by the catalog; this table copies them for reference. When the two differ,
the catalog wins.

### Functional

| ID | Requirement |
|----|-------------|
| RF-02.1 | WHEN the user creates a category with a name and a kind (income source, expense category, investment type or liability type), the system SHALL persist it. |
| RF-02.2 | WHEN the user renames a category, the system SHALL show the new name on every linked record, including past ones. |
| RF-02.3 | WHEN the user archives a category, the system SHALL keep its linked records and SHALL NOT offer it for new records. |
| RF-02.4 | WHEN the user unarchives a category, the system SHALL offer it again for new records. |
| RF-02.5 | WHEN the user lists categories, the system SHALL group them by kind, in the order defined by the user, and indicate the archived ones. |
| RF-02.6 | WHEN the user reorders the categories of a kind, the system SHALL keep that order in lists, forms and chart legends. |
| RF-02.7 | WHEN the user chooses an icon and a color for a category from the predefined accessible palette, the system SHALL use them wherever the category appears. |
| RF-03.2 | The system SHALL allow default categories to be renamed, archived and deleted like any other category. |
| RF-04.1 | WHEN the user deletes a category that has no linked records, the system SHALL remove it. |
| RF-04.2 | IF the user tries to delete a category that has linked records, THEN the system SHALL refuse and offer to archive it or move its records. |
| RF-04.3 | WHEN the user moves the records of a category to another category of the same kind, the system SHALL reassign all of them. |

### Business rules

| ID | Rule (summary) |
|----|----------------|
| RB-03 | A user accesses only the records of their own workspace (categories of another workspace are reported as not found). |
| RB-04 | Category names are unique per kind within a workspace (case-insensitive, ignoring surrounding spaces) and have 1 to 40 characters. |
| RB-05 | A category with linked records cannot be deleted. An archived category cannot be chosen for new records; existing records keep it. |
| RB-06 | Records can only be moved between categories of the same kind. |
| RB-24 | Category order and appearance (icon and color) are defined per kind by the user; new categories go to the end of their kind. |

### Decisions of this slice

- The palette is Appendix B of the catalog: 12 color tokens and 24 icon tokens. Icon and color
  are never empty; a category created without a choice uses `tag` and `slate`.
- The kind of a category cannot change after creation (follows RB-06).
- Records can be moved only to an active (not archived) category of the same kind, other than
  the source (RB-05, RB-06).
- Archived categories keep their position and take part in reordering.
- Until S3 no module has records, so every category has zero linked records. RF-04.2 and
  RF-04.3 are verified with a fake record provider in unit tests; end-to-end checks with real
  records come with S3.

## Out of scope

- Linked records themselves (entries S3, assets S6, liabilities S7, budgets S14).
- Showing categories on records, forms and charts (RF-02.2, RF-02.6, RF-02.7 on those screens):
  each later slice uses the category identifier and order defined here.
- Free tags across categories (#19).

## Acceptance tests

Backend tests live in `src/backend/tests/`; `unit/` has no I/O, `integration/` runs against
PostgreSQL. Names are indicative; each clause keeps at least one test with its ID prefix.

| Clause | Test (file::name) |
|--------|-------------------|
| RF-02.1 | `unit/categories/test_category.py::test_rf_02_1_create_category_with_name_and_kind` |
| RF-02.1 | `integration/categories/test_categories_api.py::test_rf_02_1_create_category_persists_it` |
| RF-02.2 | `integration/categories/test_categories_api.py::test_rf_02_2_rename_keeps_identifier` |
| RF-02.3 | `unit/categories/test_service.py::test_rf_02_3_archived_category_not_usable_for_new_records` |
| RF-02.3 | `integration/categories/test_categories_api.py::test_rf_02_3_archive_category` |
| RF-02.4 | `unit/categories/test_service.py::test_rf_02_4_unarchived_category_usable_again` |
| RF-02.5 | `integration/categories/test_categories_api.py::test_rf_02_5_list_grouped_by_kind_in_user_order` |
| RF-02.6 | `integration/categories/test_categories_api.py::test_rf_02_6_reorder_kind_keeps_order` |
| RF-02.6 | `unit/categories/test_service.py::test_rf_02_6_reorder_requires_every_category_of_the_kind` |
| RF-02.7 | `integration/categories/test_categories_api.py::test_rf_02_7_icon_and_color_from_palette` |
| RF-03.2 | `integration/categories/test_categories_api.py::test_rf_03_2_default_category_renamed_archived_deleted` |
| RF-04.1 | `integration/categories/test_categories_api.py::test_rf_04_1_delete_category_without_records` |
| RF-04.2 | `unit/categories/test_service.py::test_rf_04_2_delete_with_linked_records_refused` |
| RF-04.3 | `unit/categories/test_service.py::test_rf_04_3_move_records_reassigns_all` |
| RB-03 | `integration/categories/test_categories_api.py::test_rb_03_other_workspace_category_not_found` |
| RB-04 | `unit/categories/test_category.py::test_rb_04_name_has_1_to_40_characters` |
| RB-04 | `integration/categories/test_categories_api.py::test_rb_04_duplicate_name_in_kind_rejected` |
| RB-05 | `unit/categories/test_service.py::test_rb_05_category_with_records_cannot_be_deleted` |
| RB-06 | `unit/categories/test_service.py::test_rb_06_move_only_within_same_kind` |
| RB-24 | `unit/categories/test_service.py::test_rb_24_new_category_goes_to_end_of_kind` |

The categories screen (#85) adds Vitest tests with the clause IDs, and the end-to-end flow 1 of
`docs/03-testing-strategy.md` checks that the default categories exist (#86).
