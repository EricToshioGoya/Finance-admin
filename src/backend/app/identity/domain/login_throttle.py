"""Login throttling (RNF-03, SEC-04): 5 failures in 15 minutes block the e-mail for 15 minutes."""

from collections.abc import Iterable
from datetime import datetime, timedelta

MAX_FAILURES = 5
WINDOW = timedelta(minutes=15)
BLOCK = timedelta(minutes=15)
# Failures older than this can no longer influence a block and may be deleted.
RETENTION = WINDOW + BLOCK


def blocked_until(failures: Iterable[datetime]) -> datetime | None:
    """End of the latest block caused by the failures, or None if they never caused one.

    A block starts at the failure that completes 5 failures within 15 minutes.
    """
    ordered = sorted(failures)
    until: datetime | None = None
    for i in range(MAX_FAILURES - 1, len(ordered)):
        if ordered[i] - ordered[i - MAX_FAILURES + 1] <= WINDOW:
            until = ordered[i] + BLOCK
    return until


def is_blocked(failures: Iterable[datetime], now: datetime) -> bool:
    until = blocked_until(failures)
    return until is not None and now < until
