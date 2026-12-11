"""Ports of the categories module."""

from typing import Protocol
from uuid import UUID

from app.categories.domain.category import Category, CategoryKind


class CategoryRepository(Protocol):
    """Every method is scoped by workspace (RB-03)."""

    def get(self, workspace_id: UUID, category_id: UUID, *, lock: bool = False) -> Category | None:
        """`lock` holds the row until the end of the transaction."""
        ...

    def find(
        self, workspace_id: UUID, kind: CategoryKind | None = None, *, lock: bool = False
    ) -> list[Category]:
        """Ordered by kind (enum order) and position."""
        ...

    def add(self, category: Category) -> None: ...

    def save(self, categories: list[Category]) -> None:
        """Persist changes to existing categories."""
        ...

    def delete(self, category: Category) -> None: ...


class CategoryUsage(Protocol):
    """Implemented by every module that links records to categories (S3 onwards)."""

    def count_linked(self, workspace_id: UUID, category_id: UUID) -> int: ...

    def reassign(self, workspace_id: UUID, source_id: UUID, target_id: UUID) -> int:
        """Move every record of `source_id` to `target_id`; return how many moved."""
        ...
