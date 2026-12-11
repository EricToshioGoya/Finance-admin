"""Category: user-defined classification of records by kind (domain model)."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.categories.domain.errors import CategoryNameInvalidError

MAX_NAME_LENGTH = 40  # RB-04


class CategoryKind(StrEnum):
    """Kinds in display order (RF-02.5)."""

    INCOME_SOURCE = "income_source"
    EXPENSE_CATEGORY = "expense_category"
    INVESTMENT_TYPE = "investment_type"
    LIABILITY_TYPE = "liability_type"


class CategoryIcon(StrEnum):
    """Icon tokens of the palette (RF-02.7, Appendix B of the requirements)."""

    WALLET = "wallet"
    BRIEFCASE = "briefcase"
    HOME = "home"
    BUILDING = "building"
    UTENSILS = "utensils"
    SHOPPING_CART = "shopping-cart"
    CAR = "car"
    BUS = "bus"
    PLANE = "plane"
    HEART_PULSE = "heart-pulse"
    GRADUATION_CAP = "graduation-cap"
    GAMEPAD = "gamepad"
    GIFT = "gift"
    RECEIPT = "receipt"
    LANDMARK = "landmark"
    PERCENT = "percent"
    CREDIT_CARD = "credit-card"
    COINS = "coins"
    PIGGY_BANK = "piggy-bank"
    TRENDING_UP = "trending-up"
    CHART_PIE = "chart-pie"
    BITCOIN = "bitcoin"
    TAG = "tag"
    MORE_HORIZONTAL = "more-horizontal"


class CategoryColor(StrEnum):
    """Color tokens of the palette (RF-02.7, Appendix B of the requirements)."""

    SLATE = "slate"
    RED = "red"
    ORANGE = "orange"
    AMBER = "amber"
    GREEN = "green"
    TEAL = "teal"
    CYAN = "cyan"
    BLUE = "blue"
    INDIGO = "indigo"
    VIOLET = "violet"
    PINK = "pink"
    BROWN = "brown"


DEFAULT_ICON = CategoryIcon.TAG
DEFAULT_COLOR = CategoryColor.SLATE


def valid_name(name: str) -> str:
    """RB-04: 1 to 40 characters, surrounding spaces ignored."""
    cleaned = name.strip()
    if not 1 <= len(cleaned) <= MAX_NAME_LENGTH:
        raise CategoryNameInvalidError
    return cleaned


def name_key(name: str) -> str:
    """RB-04: comparison key, case-insensitive and ignoring surrounding spaces."""
    return name.strip().lower()


@dataclass(slots=True)
class Category:
    id: UUID
    workspace_id: UUID
    kind: CategoryKind  # immutable after creation (RB-06)
    name: str
    position: int
    archived: bool
    created_at: datetime
    icon: CategoryIcon = DEFAULT_ICON
    color: CategoryColor = DEFAULT_COLOR

    def __post_init__(self) -> None:
        self.name = valid_name(self.name)

    def rename(self, name: str) -> None:  # RF-02.2
        self.name = valid_name(name)

    def archive(self) -> None:  # RF-02.3
        self.archived = True

    def unarchive(self) -> None:  # RF-02.4
        self.archived = False

    def customize(
        self, icon: CategoryIcon | None = None, color: CategoryColor | None = None
    ) -> None:  # RF-02.7
        if icon is not None:
            self.icon = icon
        if color is not None:
            self.color = color
