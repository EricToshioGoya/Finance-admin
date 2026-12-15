"""Request and response bodies of /api/v1/entries (camelCase JSON, plan S3)."""

import datetime as dt
from decimal import Decimal
from typing import Any, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from pydantic.alias_generators import to_camel

from app.entries.domain.entry import EntryKind
from app.shared.domain.money import Currency, Money


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


class MoneyIn(ApiModel):
    """ADR-0004: the amount is a decimal string; a JSON number is rejected."""

    amount: str = Field(max_length=40, pattern=r"^-?\d+(\.\d+)?$")
    currency: Currency

    def to_money(self) -> Money:
        return Money(Decimal(self.amount), self.currency)


class MoneyOut(ApiModel):
    amount: str  # decimal string with 2 places, never a JSON number
    currency: Currency

    @classmethod
    def of(cls, money: Money) -> "MoneyOut":
        return cls(amount=str(money.rounded().amount), currency=money.currency)


class EntryOut(ApiModel):
    id: UUID
    kind: EntryKind
    amount: MoneyOut
    date: dt.date
    category_id: UUID
    description: str | None
    scheduled: bool  # RB-17: derived from the date and today


class TotalOut(ApiModel):
    kind: EntryKind
    amount: MoneyOut


class PeriodOut(ApiModel):
    from_: str = Field(alias="from")  # YYYY-MM
    to: str  # YYYY-MM


class EntryListOut(ApiModel):
    items: list[EntryOut]
    next_cursor: str | None
    totals: list[TotalOut]
    period: PeriodOut


class EntryCreate(ApiModel):
    kind: EntryKind
    amount: MoneyIn
    date: dt.date
    category_id: UUID
    description: str | None = Field(default=None, max_length=1000)  # 200 checked in the domain


class EntryPatch(ApiModel):
    """Partial update; the kind cannot change. `description: null` clears it."""

    amount: MoneyIn | None = None
    date: dt.date | None = None
    category_id: UUID | None = None
    description: str | None = Field(default=None, max_length=1000)

    @field_validator("amount", "date", "category_id", mode="before")
    @classmethod
    def _not_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("must not be null")
        return value

    @model_validator(mode="after")
    def _not_empty(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("at least one field is required")
        return self

    @property
    def clears_description(self) -> bool:
        return "description" in self.model_fields_set and self.description is None
