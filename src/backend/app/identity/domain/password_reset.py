"""Password reset links (RF-20, RB-19, SEC-06)."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from app.identity.domain.errors import ResetLinkInvalidError
from app.identity.domain.ports import TokenGenerator
from app.identity.domain.tokens import hash_token

LINK_LIFETIME = timedelta(minutes=30)
MAX_REQUESTS_PER_HOUR = 3
_HOUR = timedelta(hours=1)


@dataclass(slots=True)
class PasswordResetToken:
    id: UUID
    token_hash: str
    user_id: UUID
    created_at: datetime
    expires_at: datetime
    used_at: datetime | None = None

    def is_usable(self, now: datetime) -> bool:
        return self.used_at is None and now < self.expires_at

    def consume(self, now: datetime) -> None:
        """Single use: a second use or a use after 30 minutes is refused (RF-20.3)."""
        if not self.is_usable(now):
            raise ResetLinkInvalidError
        self.used_at = now


@dataclass(frozen=True, slots=True)
class IssuedResetLink:
    record: PasswordResetToken
    token: str  # goes only into the e-mailed link


def can_request_reset(previous_requests: Iterable[datetime], now: datetime) -> bool:
    """At most 3 requests per e-mail per hour are processed (RB-19)."""
    recent = sum(1 for at in previous_requests if now - at < _HOUR)
    return recent < MAX_REQUESTS_PER_HOUR


def issue_reset_link(*, user_id: UUID, tokens: TokenGenerator, now: datetime) -> IssuedResetLink:
    token = tokens.new_token()
    record = PasswordResetToken(
        id=uuid4(),
        token_hash=hash_token(token),
        user_id=user_id,
        created_at=now,
        expires_at=now + LINK_LIFETIME,
    )
    return IssuedResetLink(record=record, token=token)
