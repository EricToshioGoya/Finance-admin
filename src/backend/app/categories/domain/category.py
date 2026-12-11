"""Category: user-defined classification of records by kind (domain model)."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

MAX_NAME_LENGTH = 40  # RB-04


class CategoryKind(StrEnum):
    INCOME_SOURCE = "income_source"
    EXPENSE_CATEGORY = "expense_category"
    INVESTMENT_TYPE = "investment_type"
    LIABILITY_TYPE = "liability_type"


@dataclass(slots=True)
class Category:
    id: UUID
    workspace_id: UUID
    kind: CategoryKind
    name: str
    position: int
    archived: bool
    created_at: datetime

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not 1 <= len(self.name) <= MAX_NAME_LENGTH:
            raise ValueError("Category name must have 1 to 40 characters")
