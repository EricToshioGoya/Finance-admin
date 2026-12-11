from datetime import UTC, date, datetime

import pytest

from app.shared.domain.clock import FixedClock, SystemClock


def test_fixed_clock_is_deterministic_and_advances() -> None:
    clock = FixedClock(datetime(2026, 12, 31, 23, 30, tzinfo=UTC))
    assert clock.today() == date(2026, 12, 31)
    clock.advance(minutes=45)
    assert clock.today() == date(2027, 1, 1)


def test_fixed_clock_rejects_naive_datetime() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        FixedClock(datetime(2026, 1, 1))  # noqa: DTZ001


def test_system_clock_is_timezone_aware() -> None:
    assert SystemClock().now().tzinfo is not None
