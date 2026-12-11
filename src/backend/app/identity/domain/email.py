"""E-mail value object, normalized for uniqueness and login."""

import re
from dataclasses import dataclass
from typing import Self

from app.identity.domain.errors import InvalidEmailError

# Pragmatic check: one @, no spaces, a dot in the domain. Delivery proves the rest.
_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_LENGTH = 254


@dataclass(frozen=True, slots=True)
class Email:
    value: str

    @classmethod
    def parse(cls, raw: str) -> Self:
        normalized = raw.strip().lower()
        if len(normalized) > MAX_LENGTH or not _PATTERN.match(normalized):
            raise InvalidEmailError
        return cls(normalized)

    def __str__(self) -> str:
        return self.value
