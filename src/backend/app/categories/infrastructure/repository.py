"""SQLAlchemy repository for categories; every method is scoped by workspace (RB-03)."""

from uuid import UUID

from sqlalchemy import case, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as DbSession

from app.categories.domain.category import Category, CategoryColor, CategoryIcon, CategoryKind
from app.categories.domain.errors import CategoryNameTakenError
from app.categories.infrastructure.models import CategoryRow

# Kinds in display order (RF-02.5), not alphabetical order of the stored value.
_KIND_ORDER = case(
    {kind.value: index for index, kind in enumerate(CategoryKind)}, value=CategoryRow.kind
)


def _to_domain(row: CategoryRow) -> Category:
    return Category(
        id=row.id,
        workspace_id=row.workspace_id,
        kind=CategoryKind(row.kind),
        name=row.name,
        position=row.position,
        archived=row.archived,
        created_at=row.created_at,
        icon=CategoryIcon(row.icon),
        color=CategoryColor(row.color),
    )


def _to_row(category: Category) -> CategoryRow:
    return CategoryRow(
        id=category.id,
        workspace_id=category.workspace_id,
        kind=category.kind.value,
        name=category.name,
        position=category.position,
        archived=category.archived,
        created_at=category.created_at,
        icon=category.icon.value,
        color=category.color.value,
    )


class SqlCategoryRepository:
    def __init__(self, db: DbSession) -> None:
        self._db = db

    def _flush(self) -> None:
        try:
            self._db.flush()
        except IntegrityError as error:
            # Race between two writers: the unique index is the final guard of RB-04.
            if "uq_categories_workspace_kind_name" in str(error.orig):
                raise CategoryNameTakenError from error
            raise

    def _row(
        self, workspace_id: UUID, category_id: UUID, *, lock: bool = False
    ) -> CategoryRow | None:
        query = select(CategoryRow).where(
            CategoryRow.workspace_id == workspace_id, CategoryRow.id == category_id
        )
        if lock:
            query = query.with_for_update()
        return self._db.scalars(query).first()

    def get(self, workspace_id: UUID, category_id: UUID, *, lock: bool = False) -> Category | None:
        row = self._row(workspace_id, category_id, lock=lock)
        return _to_domain(row) if row is not None else None

    def find(
        self, workspace_id: UUID, kind: CategoryKind | None = None, *, lock: bool = False
    ) -> list[Category]:
        query = select(CategoryRow).where(CategoryRow.workspace_id == workspace_id)
        if kind is not None:
            query = query.where(CategoryRow.kind == kind.value)
        query = query.order_by(_KIND_ORDER, CategoryRow.position, CategoryRow.created_at)
        if lock:
            query = query.with_for_update()
        return [_to_domain(row) for row in self._db.scalars(query)]

    def add(self, category: Category) -> None:
        self._db.add(_to_row(category))
        self._flush()

    def add_many(self, categories: list[Category]) -> None:
        self._db.add_all(_to_row(c) for c in categories)
        self._flush()

    def save(self, categories: list[Category]) -> None:
        for category in categories:
            row = self._row(category.workspace_id, category.id)
            if row is None:
                continue  # deleted meanwhile; the caller held a lock, so this is not expected
            row.name = category.name
            row.position = category.position
            row.archived = category.archived
            row.icon = category.icon.value
            row.color = category.color.value
        self._flush()

    def delete(self, category: Category) -> None:
        row = self._row(category.workspace_id, category.id)
        if row is not None:
            self._db.delete(row)
            self._db.flush()
