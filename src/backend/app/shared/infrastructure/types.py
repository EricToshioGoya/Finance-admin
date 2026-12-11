"""Column types shared by every module."""

from datetime import datetime

from sqlalchemy import DateTime
from sqlalchemy.types import TypeDecorator


class UtcDateTime(TypeDecorator[datetime]):
    """timestamptz that always returns timezone-aware UTC datetimes."""

    impl = DateTime(timezone=True)
    cache_ok = True
