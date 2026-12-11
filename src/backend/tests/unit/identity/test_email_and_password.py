import pytest

from app.identity.domain.email import Email
from app.identity.domain.errors import InvalidEmailError, WeakPasswordError
from app.identity.domain.password import validate_password

EMAIL = Email.parse("ana@example.com")


def test_rf_01_1_email_is_normalized() -> None:
    assert Email.parse("  Ana@Example.COM ").value == "ana@example.com"


@pytest.mark.parametrize("raw", ["", "ana", "ana@", "@example.com", "a b@x.com", "ana@example"])
def test_rf_01_1_invalid_email_rejected(raw: str) -> None:
    with pytest.raises(InvalidEmailError) as exc:
        Email.parse(raw)
    assert exc.value.field_errors == {"email": "identity.email_invalid"}


def test_rf_01_1_email_longer_than_254_rejected() -> None:
    with pytest.raises(InvalidEmailError):
        Email.parse("a" * 250 + "@x.com")


def test_rnf_03_password_min_12_chars_and_not_email() -> None:
    validate_password("correct horse", EMAIL)  # 13 characters
    with pytest.raises(WeakPasswordError) as short:
        validate_password("elevenchars", EMAIL)
    assert short.value.code == "identity.password_too_short"
    long_email = Email.parse("long.address@example.com")
    with pytest.raises(WeakPasswordError) as same:
        validate_password("Long.Address@Example.com", long_email)
    assert same.value.code == "identity.password_equals_email"


def test_rnf_03_password_length_is_capped() -> None:
    with pytest.raises(WeakPasswordError) as exc:
        validate_password("x" * 129, EMAIL)
    assert exc.value.code == "identity.password_too_long"
