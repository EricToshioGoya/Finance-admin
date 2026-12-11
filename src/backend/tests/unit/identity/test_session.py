from datetime import UTC, datetime, timedelta
from uuid import uuid4

from app.identity.domain.session import StartedSession, start_session
from app.identity.domain.tokens import hash_token, tokens_match
from tests.unit.identity.fakes import SequenceTokens

T0 = datetime(2026, 12, 11, 8, 0, tzinfo=UTC)


def _start(tokens: SequenceTokens | None = None) -> StartedSession:
    return start_session(
        user_id=uuid4(), workspace_id=uuid4(), tokens=tokens or SequenceTokens(), now=T0
    )


def test_rnf_03_session_idle_and_absolute_timeout() -> None:
    session = _start().session
    assert not session.is_expired(T0 + timedelta(minutes=59))
    assert session.is_expired(T0 + timedelta(minutes=60))  # idle timeout
    # Activity every 50 minutes keeps it alive until the 12-hour absolute limit.
    now = T0
    while now + timedelta(minutes=50) < T0 + timedelta(hours=12):
        now += timedelta(minutes=50)
        assert not session.is_expired(now)
        session.touch(now)
    assert session.is_expired(T0 + timedelta(hours=12))


def test_rnf_03_session_token_stored_only_as_hash() -> None:
    started = _start()
    assert started.session.token_hash == hash_token(started.token)
    assert started.token not in started.session.token_hash
    assert tokens_match(started.token, started.session.token_hash)
    assert not tokens_match("other", started.session.token_hash)


def test_rnf_03_every_login_gets_new_identifier_and_csrf_token() -> None:
    tokens = SequenceTokens()
    first, second = _start(tokens), _start(tokens)
    assert first.token != second.token
    assert first.session.csrf_token != second.session.csrf_token
    assert first.session.csrf_token != first.token
