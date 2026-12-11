"""SQLAlchemy repository for categories; every method is scoped by workspace (RB-03)."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.categories.domain.category import Category, CategoryKind
from app.categories.infrastructure.models import CategoryRow


class SqlCategoryRepository:
    def __init__(self, db: DbSession) -> None:
        self._db = db

    def add_many(self, categories: list[Category]) -> None:
        self._db.add_all(
            CategoryRow(
                id=c.id,
                workspace_id=c.workspace_id,
                kind=c.kind.value,
                name=c.name,
                position=c.position,
                archived=c.archived,
                created_at=c.created_at,
            )
            for c in categories
        )
        self._db.flush()

    def list(self, workspace_id: UUID) -> list[Category]:
        rows = self._db.scalars(
            select(CategoryRow)
            .where(CategoryRow.workspace_id == workspace_id)
            .order_by(CategoryRow.kind, CategoryRow.position)
        )
        return [
            Category(
                id=r.id,
                workspace_id=r.workspace_id,
                kind=CategoryKind(r.kind),
                name=r.name,
                position=r.position,
                archived=r.archived,
                created_at=r.created_at,
            )
            for r in rows
        ]
