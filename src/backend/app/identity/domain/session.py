"""Server-side session (ADR-0005, SEC-02, RNF-03)."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from app.identity.domain.ports import TokenGenerator
from app.identity.domain.tokens import hash_token

IDLE_TIMEOUT = timedelta(minutes=60)
ABSOLUTE_LIFETIME = timedelta(hours=12)


@dataclass(slots=True)
class Session:
    id: UUID
    token_hash: str
    user_id: UUID
    workspace_id: UUID
    csrf_token: str
    created_at: datetime
    last_seen_at: datetime

    def expires_at(self) -> datetime:
        return min(self.last_seen_at + IDLE_TIMEOUT, self.created_at + ABSOLUTE_LIFETIME)

    def is_expired(self, now: datetime) -> bool:
        return now >= self.expires_at()

    def touch(self, now: datetime) -> None:
        """Record activity; extends the idle window but never the absolute lifetime."""
        self.last_seen_at = now


@dataclass(frozen=True, slots=True)
class StartedSession:
    session: Session
    token: str  # sent once in the cookie; never stored


def start_session(
    *, user_id: UUID, workspace_id: UUID, tokens: TokenGenerator, now: datetime
) -> StartedSession:
    """Always a new identifier: login and password change rotate it (session fixation)."""
    token = tokens.new_token()
    session = Session(
        id=uuid4(),
        token_hash=hash_token(token),
        user_id=user_id,
        workspace_id=workspace_id,
        csrf_token=tokens.new_token(),
        created_at=now,
        last_seen_at=now,
    )
    return StartedSession(session=session, token=token)
