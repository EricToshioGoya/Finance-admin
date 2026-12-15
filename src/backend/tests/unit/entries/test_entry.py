from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from app.entries.domain.entry import Entry, EntryKind, valid_amount, valid_description
from app.entries.domain.errors import EntryAmountInvalidError, EntryDescriptionInvalidError
from app.shared.domain.money import Currency, Money

NOW = datetime(2026, 12, 15, 12, tzinfo=UTC)
TODAY = NOW.date()


def _entry(kind: EntryKind, day: date, amount: str = "10.00") -> Entry:
    return Entry.create(
        id=uuid4(),
        workspace_id=uuid4(),
        kind=kind,
        category_id=uuid4(),
        amount=Money(Decimal(amount), Currency.BRL),
        date=day,
        description=None,
        now=NOW,
    )


@pytest.mark.parametrize(
    "amount", ["0.01", "1", "10.5", "10.50", "10.500", "1E+2", "9999999999999999.99"]
)
def test_rb_01_amount_positive_with_2_decimals(amount: str) -> None:
    money = valid_amount(Money(Decimal(amount), Currency.BRL))
    assert money.amount == Decimal(amount)
    assert money.amount.as_tuple().exponent == -2  # stored with 2 places (RNF-02)


@pytest.mark.parametrize("amount", ["0", "0.00", "-1", "10.505", "0.001", "10000000000000000"])
def test_rb_01_amount_zero_negative_or_3_decimals_rejected(amount: str) -> None:
    with pytest.raises(EntryAmountInvalidError) as error:
        valid_amount(Money(Decimal(amount), Currency.BRL))
    assert error.value.field_errors == {"amount": "entries.amount_invalid"}


def test_rb_02_currency_among_brl_usd_eur() -> None:
    assert {c.value for c in Currency} == {"BRL", "USD", "EUR"}
    for currency in Currency:
        entry = _entry(EntryKind.INCOME, TODAY)
        entry.edit(amount=Money(Decimal("5"), currency), now=NOW)
        assert entry.amount.currency is currency


def test_rnf_02_amount_is_decimal_never_float() -> None:
    with pytest.raises(TypeError):
        Money(10.5, Currency.BRL)  # type: ignore[arg-type]
    assert isinstance(_entry(EntryKind.EXPENSE, TODAY, "0.10").amount.amount, Decimal)
    total = sum(
        (_entry(EntryKind.EXPENSE, TODAY, "0.10").amount.amount for _ in range(3)), Decimal(0)
    )
    assert total == Decimal("0.30")  # exact, unlike 0.1 + 0.1 + 0.1 in binary floating point


def test_rf_05_6_future_income_is_scheduled() -> None:
    assert _entry(EntryKind.INCOME, date(2027, 1, 5)).is_scheduled(TODAY)


def test_rf_06_6_future_expense_is_scheduled() -> None:
    assert _entry(EntryKind.EXPENSE, date(2026, 12, 16)).is_scheduled(TODAY)


def test_rb_17_scheduled_only_after_today() -> None:
    assert not _entry(EntryKind.EXPENSE, TODAY).is_scheduled(TODAY)
    assert not _entry(EntryKind.EXPENSE, date(2020, 1, 1)).is_scheduled(TODAY)
    assert _entry(EntryKind.EXPENSE, date(2026, 12, 16)).is_scheduled(TODAY)


def test_description_trimmed_blank_is_none_and_limited() -> None:
    assert valid_description("  Rent  ") == "Rent"
    assert valid_description("   ") is None
    assert valid_description(None) is None
    assert valid_description("x" * 200) == "x" * 200
    with pytest.raises(EntryDescriptionInvalidError):
        valid_description("x" * 201)


def test_rf_05_2_edit_changes_only_given_fields() -> None:
    entry = _entry(EntryKind.INCOME, TODAY)
    entry.edit(description="Bonus", now=NOW)
    entry.edit(date=date(2026, 11, 30), now=NOW)
    assert (entry.amount.amount, entry.date, entry.description) == (
        Decimal("10.00"),
        date(2026, 11, 30),
        "Bonus",
    )
    entry.edit(clear_description=True, now=NOW)
    assert entry.description is None
    assert entry.kind is EntryKind.INCOME
