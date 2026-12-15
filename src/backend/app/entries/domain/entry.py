"""Entry: an income or expense with amount, currency and date (domain model)."""

import datetime as dt
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from app.entries.domain.errors import EntryAmountInvalidError, EntryDescriptionInvalidError
from app.shared.domain.money import Money

MAX_DESCRIPTION_LENGTH = 200
# NUMERIC(18,2): 16 integer digits.
_MAX_AMOUNT = Decimal("9999999999999999.99")


class EntryKind(StrEnum):
    INCOME = "income"
    EXPENSE = "expense"


def valid_amount(amount: Money) -> Money:
    """RB-01, RNF-02: positive, at most 2 decimal places, exact (stored with 2 places)."""
    value = amount.amount
    exponent = value.normalize().as_tuple().exponent  # "10.50" has 2 places, "10.505" has 3
    if not isinstance(exponent, int) or exponent < -2 or not Decimal(0) < value <= _MAX_AMOUNT:
        raise EntryAmountInvalidError
    return Money(value.quantize(Decimal("0.01")), amount.currency)


def valid_description(description: str | None) -> str | None:
    """Optional; trimmed; blank means none; at most 200 characters."""
    if description is None:
        return None
    cleaned = description.strip()
    if len(cleaned) > MAX_DESCRIPTION_LENGTH:
        raise EntryDescriptionInvalidError
    return cleaned or None


@dataclass(slots=True)
class Entry:
    id: UUID
    workspace_id: UUID
    kind: EntryKind  # never changes after creation (spec S3)
    category_id: UUID
    amount: Money
    date: dt.date
    description: str | None
    created_at: dt.datetime
    updated_at: dt.datetime

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        workspace_id: UUID,
        kind: EntryKind,
        category_id: UUID,
        amount: Money,
        date: dt.date,
        description: str | None,
        now: dt.datetime,
    ) -> "Entry":
        """RF-05.1, RF-06.1: any date is accepted, including future ones (RB-17)."""
        return cls(
            id=id,
            workspace_id=workspace_id,
            kind=kind,
            category_id=category_id,
            amount=valid_amount(amount),
            date=date,
            description=valid_description(description),
            created_at=now,
            updated_at=now,
        )

    def edit(
        self,
        *,
        amount: Money | None = None,
        date: dt.date | None = None,
        category_id: UUID | None = None,
        description: str | None = None,
        clear_description: bool = False,
        now: dt.datetime,
    ) -> None:
        """RF-05.2, RF-06.2: change only the fields given; the kind stays."""
        if amount is not None:
            self.amount = valid_amount(amount)
        if date is not None:
            self.date = date
        if category_id is not None:
            self.category_id = category_id
        if clear_description:
            self.description = None
        elif description is not None:
            self.description = valid_description(description)
        self.updated_at = now

    def is_scheduled(self, today: dt.date) -> bool:
        """RB-17: dated after today; derived, never stored."""
        return self.date > today
