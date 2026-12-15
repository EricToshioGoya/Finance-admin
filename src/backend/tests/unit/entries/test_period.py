from datetime import date

import pytest

from app.entries.domain.errors import PeriodInvalidError
from app.entries.domain.period import Period


def test_rf_05_5_default_period_is_the_current_month() -> None:
    period = Period.month_of(date(2026, 12, 15))
    assert (period.starts_on, period.ends_before) == (date(2026, 12, 1), date(2027, 1, 1))
    assert period.contains(date(2026, 12, 31))
    assert not period.contains(date(2027, 1, 1))


def test_rf_06_5_range_of_months() -> None:
    period = Period.of_months(date(2026, 11, 20), date(2027, 2, 3))
    assert (period.starts_on, period.ends_before) == (date(2026, 11, 1), date(2027, 3, 1))


@pytest.mark.parametrize(
    ("first", "last"),
    [(date(2026, 12, 1), date(2026, 11, 1)), (date(2025, 1, 1), date(2027, 1, 1))],
)
def test_period_reversed_or_longer_than_24_months_rejected(first: date, last: date) -> None:
    with pytest.raises(PeriodInvalidError):
        Period.of_months(first, last)
