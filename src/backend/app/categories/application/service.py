"""Application services of the categories module (entry point for other modules).

Plan: .specify/plans/s2-categories.md. Each public method runs inside the caller's transaction
and is scoped by the workspace of the session (RB-03).
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy.orm import Session as DbSession

from app.categories.domain.category import (
    DEFAULT_COLOR,
    DEFAULT_ICON,
    Category,
    CategoryColor,
    CategoryIcon,
    CategoryKind,
    valid_name,
)
from app.categories.domain.defaults import default_categories
from app.categories.domain.errors import CategoryInUseError, CategoryNotFoundError
from app.categories.domain.ports import CategoryRepository, CategoryUsage
from app.categories.domain.rules import (
    apply_order,
    ensure_move_target,
    ensure_unique_name,
    ensure_usable_for_new_record,
    next_position,
)
from app.categories.infrastructure.repository import SqlCategoryRepository
from app.shared.domain.clock import Clock
from app.shared.domain.language import Language

__all__ = [
    "CategoriesConfig",
    "Category",
    "CategoryKind",
    "CategoryService",
    "CategoryUsage",
    "UsageFactory",
    "category_service",
    "create_default_categories",
    "list_categories",
]

# Builds a module's CategoryUsage on the request's database session, so linked-record checks
# run in the same transaction as the category operation (plan S3, linked records).
UsageFactory = Callable[[DbSession], CategoryUsage]


def create_default_categories(
    db: DbSession, workspace_id: UUID, language: Language, now: datetime
) -> None:
    """RF-03.1: called in the same transaction that creates the workspace."""
    SqlCategoryRepository(db).add_many(default_categories(workspace_id, language, now))


def list_categories(db: DbSession, workspace_id: UUID) -> list[Category]:
    return SqlCategoryRepository(db).find(workspace_id)


@dataclass(frozen=True, slots=True)
class CategoriesConfig:
    clock: Clock
    # Modules that link records to categories (entries from S3 onwards).
    usage_factories: Sequence[UsageFactory] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class CategoryChanges:
    """Partial update; `None` keeps the current value."""

    name: str | None = None
    icon: CategoryIcon | None = None
    color: CategoryColor | None = None
    archived: bool | None = None


class CategoryService:
    def __init__(
        self,
        repository: CategoryRepository,
        config: CategoriesConfig,
        usages: Sequence[CategoryUsage] = (),
    ) -> None:
        self._repo = repository
        self._cfg = config
        self._usages = tuple(usages)

    # RF-02.5
    def list_categories(self, workspace_id: UUID) -> list[Category]:
        return self._repo.find(workspace_id)

    # RF-02.1, RF-02.7, RB-04, RB-24
    def create(
        self,
        workspace_id: UUID,
        *,
        name: str,
        kind: CategoryKind,
        icon: CategoryIcon | None = None,
        color: CategoryColor | None = None,
    ) -> Category:
        name = valid_name(name)
        same_kind = self._repo.find(workspace_id, kind, lock=True)
        ensure_unique_name(same_kind, name)
        category = Category(
            id=uuid4(),
            workspace_id=workspace_id,
            kind=kind,
            name=name,
            position=next_position(same_kind),
            archived=False,
            created_at=self._cfg.clock.now(),
            icon=icon or DEFAULT_ICON,
            color=color or DEFAULT_COLOR,
        )
        self._repo.add(category)
        return category

    # RF-02.2, RF-02.3, RF-02.4, RF-02.7, RF-03.2, RB-04
    def update(self, workspace_id: UUID, category_id: UUID, changes: CategoryChanges) -> Category:
        category = self._get(workspace_id, category_id, lock=True)
        if changes.name is not None:
            name = valid_name(changes.name)
            ensure_unique_name(
                self._repo.find(workspace_id, category.kind), name, exclude_id=category.id
            )
            category.rename(name)
        category.customize(changes.icon, changes.color)
        if changes.archived is True:
            category.archive()
        elif changes.archived is False:
            category.unarchive()
        self._repo.save([category])
        return category

    # RF-02.6, RB-24
    def reorder(self, workspace_id: UUID, kind: CategoryKind, ids: list[UUID]) -> list[Category]:
        ordered = apply_order(self._repo.find(workspace_id, kind, lock=True), ids)
        self._repo.save(ordered)
        return ordered

    # RF-03.2, RF-04.1, RF-04.2, RB-05
    def delete(self, workspace_id: UUID, category_id: UUID) -> None:
        category = self._get(workspace_id, category_id, lock=True)
        if self._linked(workspace_id, category_id) > 0:
            raise CategoryInUseError
        self._repo.delete(category)

    # RF-04.3, RB-05, RB-06
    def move_records(self, workspace_id: UUID, source_id: UUID, target_id: UUID) -> int:
        source = self._get(workspace_id, source_id, lock=True)
        target = self._repo.get(workspace_id, target_id, lock=True)
        if target is None:
            raise CategoryNotFoundError("targetId")
        ensure_move_target(source, target)
        return sum(u.reassign(workspace_id, source_id, target_id) for u in self._usages)

    # RF-02.3, RF-02.4, RB-05: called by modules that create records (S3 onwards)
    def ensure_usable_for_new_record(
        self, workspace_id: UUID, category_id: UUID, kind: CategoryKind, field: str
    ) -> Category:
        category = self._repo.get(workspace_id, category_id)
        if category is None:
            raise CategoryNotFoundError(field)
        ensure_usable_for_new_record(category, kind, field)
        return category

    def _get(self, workspace_id: UUID, category_id: UUID, *, lock: bool = False) -> Category:
        category = self._repo.get(workspace_id, category_id, lock=lock)
        if category is None:
            raise CategoryNotFoundError
        return category

    def _linked(self, workspace_id: UUID, category_id: UUID) -> int:
        return sum(u.count_linked(workspace_id, category_id) for u in self._usages)


def category_service(db: DbSession, config: CategoriesConfig) -> CategoryService:
    """Service on the request session, with every registered CategoryUsage."""
    return CategoryService(
        SqlCategoryRepository(db), config, [make(db) for make in config.usage_factories]
    )
