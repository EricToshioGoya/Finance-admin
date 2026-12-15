"""Period of whole months used to list entries (RF-05.5, RF-06.5, RF-16.1)."""

import datetime as dt
from dataclasses import dataclass

from app.entries.domain.errors import PeriodInvalidError

MAX_MONTHS = 24


def _months(day: dt.date) -> int:
    return day.year * 12 + day.month - 1


def _first_day(months: int) -> dt.date:
    return dt.date(months // 12, months % 12 + 1, 1)


@dataclass(frozen=True, slots=True)
class Period:
    """From the first day of `first` month up to the last day of `last` month."""

    first: dt.date
    last: dt.date

    @classmethod
    def of_months(cls, first: dt.date, last: dt.date) -> "Period":
        first, last = first.replace(day=1), last.replace(day=1)
        span = _months(last) - _months(first) + 1
        if not 1 <= span <= MAX_MONTHS:
            raise PeriodInvalidError
        return cls(first, last)

    @classmethod
    def month_of(cls, day: dt.date) -> "Period":
        """RF-16.1: the default period is the current month."""
        return cls.of_months(day, day)

    @property
    def starts_on(self) -> dt.date:
        return self.first

    @property
    def ends_before(self) -> dt.date:
        """First day after the period (exclusive bound)."""
        return _first_day(_months(self.last) + 1)

    def contains(self, day: dt.date) -> bool:
        return self.starts_on <= day < self.ends_before
