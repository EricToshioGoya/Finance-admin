"""Application services of the categories module (entry point for other modules)."""

from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session as DbSession

from app.categories.domain.category import Category
from app.categories.domain.defaults import default_categories
from app.categories.infrastructure.repository import SqlCategoryRepository
from app.shared.domain.language import Language


def create_default_categories(
    db: DbSession, workspace_id: UUID, language: Language, now: datetime
) -> None:
    """RF-03.1: called in the same transaction that creates the workspace."""
    SqlCategoryRepository(db).add_many(default_categories(workspace_id, language, now))


def list_categories(db: DbSession, workspace_id: UUID) -> list[Category]:
    return SqlCategoryRepository(db).list(workspace_id)
