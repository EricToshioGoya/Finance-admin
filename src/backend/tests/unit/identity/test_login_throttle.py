from datetime import UTC, datetime, timedelta

from hypothesis import given
from hypothesis import strategies as st

from app.identity.domain.login_throttle import blocked_until, is_blocked

T0 = datetime(2026, 12, 11, 8, 0, tzinfo=UTC)


def _at(*minutes: float) -> list[datetime]:
    return [T0 + timedelta(minutes=m) for m in minutes]


def test_rnf_03_five_failures_block_for_15_minutes() -> None:
    failures = _at(0, 2, 4, 6, 8)
    assert blocked_until(failures) == T0 + timedelta(minutes=23)
    assert is_blocked(failures, T0 + timedelta(minutes=22, seconds=59))
    assert not is_blocked(failures, T0 + timedelta(minutes=23))


def test_rnf_03_four_failures_do_not_block() -> None:
    assert not is_blocked(_at(0, 1, 2, 3), T0 + timedelta(minutes=4))


def test_rnf_03_failures_spread_over_more_than_15_minutes_do_not_block() -> None:
    assert blocked_until(_at(0, 4, 8, 12, 16)) is None


@given(st.lists(st.integers(min_value=0, max_value=600), max_size=30))
def test_rnf_03_block_never_exceeds_15_minutes_after_last_failure(minutes: list[int]) -> None:
    failures = _at(*minutes)
    until = blocked_until(failures)
    if until is not None:
        assert until <= max(failures) + timedelta(minutes=15)
