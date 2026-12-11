from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.identity.domain.errors import ResetLinkInvalidError
from app.identity.domain.password_reset import IssuedResetLink, can_request_reset, issue_reset_link
from app.identity.domain.tokens import hash_token
from tests.unit.identity.fakes import SequenceTokens

T0 = datetime(2026, 12, 11, 8, 0, tzinfo=UTC)


def _issue() -> IssuedResetLink:
    return issue_reset_link(user_id=uuid4(), tokens=SequenceTokens(), now=T0)


def test_rb_19_token_single_use_and_expires_after_30_minutes() -> None:
    link = _issue()
    assert link.record.token_hash == hash_token(link.token)
    link.record.consume(T0 + timedelta(minutes=29))
    with pytest.raises(ResetLinkInvalidError):
        link.record.consume(T0 + timedelta(minutes=29))  # already used


def test_rf_20_3_expired_link_refused() -> None:
    link = _issue()
    with pytest.raises(ResetLinkInvalidError) as exc:
        link.record.consume(T0 + timedelta(minutes=30))
    assert exc.value.code == "identity.reset_link_invalid"
    assert link.record.used_at is None


def test_rb_19_at_most_3_requests_per_hour() -> None:
    now = T0 + timedelta(hours=2)
    recent = [now - timedelta(minutes=m) for m in (5, 20, 59)]
    assert can_request_reset(recent[:2], now)
    assert not can_request_reset(recent, now)
    # A request older than one hour no longer counts.
    assert can_request_reset([*recent[:2], now - timedelta(minutes=60)], now)
