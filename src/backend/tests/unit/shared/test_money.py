from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.shared.domain.money import Currency, CurrencyMismatchError, Money

amounts = st.decimals(min_value=-(10**12), max_value=10**12, places=2, allow_nan=False)
currencies = st.sampled_from(Currency)


@given(amounts, amounts, currencies)
def test_addition_is_commutative_and_keeps_currency(a: Decimal, b: Decimal, c: Currency) -> None:
    assert Money(a, c) + Money(b, c) == Money(b, c) + Money(a, c)
    assert (Money(a, c) + Money(b, c)).currency == c


@given(amounts, amounts)
def test_mixing_currencies_raises(a: Decimal, b: Decimal) -> None:
    with pytest.raises(CurrencyMismatchError):
        Money(a, Currency.BRL) + Money(b, Currency.USD)
    with pytest.raises(CurrencyMismatchError):
        Money(a, Currency.BRL) - Money(b, Currency.EUR)


@given(amounts, currencies)
def test_subtracting_itself_is_zero(a: Decimal, c: Currency) -> None:
    assert (Money(a, c) - Money(a, c)).amount == 0


def test_float_amount_is_rejected() -> None:
    with pytest.raises(TypeError):
        Money(0.1, Currency.BRL)  # type: ignore[arg-type]


def test_non_finite_amount_is_rejected() -> None:
    with pytest.raises(ValueError, match="finite"):
        Money(Decimal("NaN"), Currency.BRL)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("0.125", "0.12"), ("0.135", "0.14"), ("-0.125", "-0.12"), ("1.005", "1.00")],
)
def test_rounding_is_half_to_even(raw: str, expected: str) -> None:
    assert Money(Decimal(raw), Currency.BRL).rounded().amount == Decimal(expected)


def test_zero_and_negation() -> None:
    zero = Money.zero(Currency.EUR)
    assert zero.amount == Decimal("0.00")
    assert -Money(Decimal("5"), Currency.EUR) == Money(Decimal("-5"), Currency.EUR)
