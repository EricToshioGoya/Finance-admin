"""Request and response bodies of /api/v1/categories (camelCase JSON, plan S2)."""

from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel

from app.categories.domain.category import CategoryColor, CategoryIcon, CategoryKind


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


class CategoryOut(ApiModel):
    id: UUID
    kind: CategoryKind
    name: str
    position: int
    archived: bool
    icon: CategoryIcon
    color: CategoryColor


class CategoryListOut(ApiModel):
    items: list[CategoryOut]


class CategoryCreate(ApiModel):
    # Length rules (1-40 after trimming) are domain rules (RB-04); the cap only bounds payloads.
    name: str = Field(max_length=200)
    kind: CategoryKind
    icon: CategoryIcon | None = None
    color: CategoryColor | None = None


class CategoryPatch(ApiModel):
    """Partial update; an absent field keeps its value, `null` is refused (plan S2)."""

    name: str | None = Field(default=None, max_length=200)
    icon: CategoryIcon | None = None
    color: CategoryColor | None = None
    archived: bool | None = None

    @field_validator("name", "icon", "color", "archived", mode="before")
    @classmethod
    def _not_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("null is not allowed")
        return value


class ReorderRequest(ApiModel):
    kind: CategoryKind
    ids: list[UUID] = Field(max_length=500)


class MoveRecordsRequest(ApiModel):
    target_id: UUID


class MoveRecordsOut(ApiModel):
    moved: int
