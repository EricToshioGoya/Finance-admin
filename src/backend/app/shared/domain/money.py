"""Money value object (ADR-0004): Decimal amount plus ISO 4217 currency."""

from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from enum import StrEnum
from typing import Self


class Currency(StrEnum):
    """Currencies accepted in the alpha (RB-02)."""

    BRL = "BRL"
    USD = "USD"
    EUR = "EUR"


class CurrencyMismatchError(ValueError):
    """Arithmetic between different currencies must go through the fx module."""


_CENT = Decimal("0.01")


@dataclass(frozen=True, slots=True)
class Money:
    amount: Decimal
    currency: Currency

    def __post_init__(self) -> None:
        if not isinstance(self.amount, Decimal):
            raise TypeError("Money amount must be a Decimal, never float")
        if not self.amount.is_finite():
            raise ValueError("Money amount must be finite")

    @classmethod
    def zero(cls, currency: Currency) -> Self:
        return cls(Decimal("0.00"), currency)

    def _check(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise CurrencyMismatchError(f"{self.currency} vs {other.currency}")

    def __add__(self, other: "Money") -> "Money":
        self._check(other)
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        self._check(other)
        return Money(self.amount - other.amount, self.currency)

    def __neg__(self) -> "Money":
        return Money(-self.amount, self.currency)

    def rounded(self) -> "Money":
        """Half-to-even to 2 decimal places, used at storage and display boundaries."""
        return Money(self.amount.quantize(_CENT, rounding=ROUND_HALF_EVEN), self.currency)
