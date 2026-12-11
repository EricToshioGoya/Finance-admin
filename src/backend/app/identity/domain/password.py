"""Password policy (RNF-03, SEC-01)."""

from app.identity.domain.email import Email
from app.identity.domain.errors import WeakPasswordError

MIN_LENGTH = 12
# argon2 accepts any length; a cap avoids hashing huge payloads (DoS).
MAX_LENGTH = 128


def validate_password(password: str, email: Email, *, field: str = "password") -> None:
    """Raise WeakPasswordError unless the password meets the policy."""
    if len(password) < MIN_LENGTH:
        raise WeakPasswordError("identity.password_too_short", field)
    if len(password) > MAX_LENGTH:
        raise WeakPasswordError("identity.password_too_long", field)
    if password.strip().lower() == email.value:
        raise WeakPasswordError("identity.password_equals_email", field)
