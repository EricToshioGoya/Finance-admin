"""In-memory fakes for the categories ports."""

from collections import defaultdict
from dataclasses import replace
from uuid import UUID

from app.categories.domain.category import Category, CategoryKind

KIND_ORDER = list(CategoryKind)


class InMemoryCategoryRepository:
    def __init__(self) -> None:
        self.rows: dict[UUID, Category] = {}

    def get(self, workspace_id: UUID, category_id: UUID, *, lock: bool = False) -> Category | None:
        row = self.rows.get(category_id)
        return replace(row) if row and row.workspace_id == workspace_id else None

    def find(
        self, workspace_id: UUID, kind: CategoryKind | None = None, *, lock: bool = False
    ) -> list[Category]:
        rows = [
            replace(c)
            for c in self.rows.values()
            if c.workspace_id == workspace_id and (kind is None or c.kind is kind)
        ]
        return sorted(rows, key=lambda c: (KIND_ORDER.index(c.kind), c.position))

    def add(self, category: Category) -> None:
        self.rows[category.id] = replace(category)

    def save(self, categories: list[Category]) -> None:
        for c in categories:
            assert c.id in self.rows
            self.rows[c.id] = replace(c)

    def delete(self, category: Category) -> None:
        del self.rows[category.id]


class FakeUsage:
    """Records linked to categories, as a later module (entries, assets...) would keep them."""

    def __init__(self) -> None:
        self.records: dict[UUID, list[str]] = defaultdict(list)

    def link(self, category_id: UUID, *records: str) -> None:
        self.records[category_id].extend(records)

    def count_linked(self, workspace_id: UUID, category_id: UUID) -> int:
        return len(self.records[category_id])

    def reassign(self, workspace_id: UUID, source_id: UUID, target_id: UUID) -> int:
        moved = self.records.pop(source_id, [])
        self.records[target_id].extend(moved)
        return len(moved)
