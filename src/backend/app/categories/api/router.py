"""Routes of /api/v1/categories (plan: .specify/plans/s2-categories.md)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response, status

from app.categories.api.schemas import (
    CategoryCreate,
    CategoryListOut,
    CategoryOut,
    CategoryPatch,
    MoveRecordsOut,
    MoveRecordsRequest,
    ReorderRequest,
)
from app.categories.application.service import CategoriesConfig, CategoryChanges, CategoryService
from app.categories.domain.category import Category
from app.categories.infrastructure.repository import SqlCategoryRepository
from app.identity.api.dependencies import Current
from app.shared.api.deps import Db

router = APIRouter(prefix="/api/v1/categories", tags=["categories"])


def category_service(request: Request, db: Db) -> CategoryService:
    config: CategoriesConfig = request.app.state.categories_config
    return CategoryService(SqlCategoryRepository(db), config)


Categories = Annotated[CategoryService, Depends(category_service)]


def _out(c: Category) -> CategoryOut:
    return CategoryOut(
        id=c.id,
        kind=c.kind,
        name=c.name,
        position=c.position,
        archived=c.archived,
        icon=c.icon,
        color=c.color,
    )


@router.get("")
def list_categories(current: Current, categories: Categories) -> CategoryListOut:
    """RF-02.5: every category of the workspace, by kind and position, archived ones flagged."""
    return CategoryListOut(
        items=[_out(c) for c in categories.list_categories(current.workspace.id)]
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_category(body: CategoryCreate, current: Current, categories: Categories) -> CategoryOut:
    """RF-02.1, RF-02.7, RB-04, RB-24."""
    return _out(
        categories.create(
            current.workspace.id, name=body.name, kind=body.kind, icon=body.icon, color=body.color
        )
    )


@router.put("/order")
def reorder_categories(
    body: ReorderRequest, current: Current, categories: Categories
) -> CategoryListOut:
    """RF-02.6, RB-24: full list of one kind, archived ones included."""
    ordered = categories.reorder(current.workspace.id, body.kind, body.ids)
    return CategoryListOut(items=[_out(c) for c in ordered])


@router.patch("/{category_id}")
def update_category(
    category_id: UUID, body: CategoryPatch, current: Current, categories: Categories
) -> CategoryOut:
    """RF-02.2 - RF-02.4, RF-02.7, RF-03.2, RB-04."""
    changes = CategoryChanges(
        name=body.name, icon=body.icon, color=body.color, archived=body.archived
    )
    return _out(categories.update(current.workspace.id, category_id, changes))


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: UUID, current: Current, categories: Categories) -> Response:
    """RF-03.2, RF-04.1, RF-04.2, RB-05."""
    categories.delete(current.workspace.id, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{category_id}/move-records")
def move_records(
    category_id: UUID, body: MoveRecordsRequest, current: Current, categories: Categories
) -> MoveRecordsOut:
    """RF-04.3, RB-05, RB-06."""
    return MoveRecordsOut(
        moved=categories.move_records(current.workspace.id, category_id, body.target_id)
    )
