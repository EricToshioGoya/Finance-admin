"""Rules over sets of categories (RB-04, RB-05, RB-06, RB-24)."""

from uuid import UUID

from app.categories.domain.category import Category, CategoryKind, name_key
from app.categories.domain.errors import (
    CategoryArchivedError,
    CategoryKindMismatchError,
    CategoryNameTakenError,
    CategoryOrderMismatchError,
    SameCategoryError,
)


def ensure_unique_name(
    same_kind: list[Category], name: str, exclude_id: UUID | None = None
) -> None:
    """RB-04: unique per kind in a workspace, case-insensitive, ignoring surrounding spaces."""
    key = name_key(name)
    if any(c.id != exclude_id and name_key(c.name) == key for c in same_kind):
        raise CategoryNameTakenError


def next_position(same_kind: list[Category]) -> int:
    """RB-24: new categories go to the end of their kind."""
    return max((c.position for c in same_kind), default=-1) + 1


def apply_order(same_kind: list[Category], ids: list[UUID]) -> list[Category]:
    """RF-02.6: `ids` must list every category of the kind once; positions become 0..n-1."""
    by_id = {c.id: c for c in same_kind}
    if len(ids) != len(set(ids)) or set(ids) != set(by_id):
        raise CategoryOrderMismatchError
    ordered = [by_id[i] for i in ids]
    for position, category in enumerate(ordered):
        category.position = position
    return ordered


def ensure_move_target(source: Category, target: Category) -> None:
    """RB-06: same kind; RB-05: an archived category takes no records."""
    if source.id == target.id:
        raise SameCategoryError
    if source.kind is not target.kind:
        raise CategoryKindMismatchError
    if target.archived:
        raise CategoryArchivedError


def ensure_usable_for_new_record(category: Category, kind: CategoryKind, field: str) -> None:
    """RF-02.3, RF-02.4, RB-05: a new record needs an active category of the expected kind."""
    if category.kind is not kind:
        raise CategoryKindMismatchError(field)
    if category.archived:
        raise CategoryArchivedError(field)
