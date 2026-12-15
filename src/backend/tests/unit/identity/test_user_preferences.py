from datetime import UTC, datetime
from uuid import uuid4

from app.identity.domain.email import Email
from app.identity.domain.user import User
from app.shared.domain.language import Language
from app.shared.domain.theme import Theme


def _user() -> User:
    return User(
        id=uuid4(),
        email=Email.parse("ana@example.com"),
        password_hash="hash",
        language=Language.PT_BR,
        created_at=datetime(2026, 12, 15, tzinfo=UTC),
    )


def test_rf_19_3_new_user_has_no_saved_theme() -> None:
    assert _user().theme is None


def test_rf_17_3_change_language() -> None:
    user = _user()
    user.change_preferences(language=Language.EN_US, theme=None)
    assert user.language is Language.EN_US
    assert user.theme is None  # untouched


def test_rf_19_2_change_theme() -> None:
    user = _user()
    user.change_preferences(language=None, theme=Theme.DARK)
    assert user.theme is Theme.DARK
    assert user.language is Language.PT_BR  # untouched
