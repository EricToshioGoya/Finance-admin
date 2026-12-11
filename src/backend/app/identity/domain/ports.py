"""Ports of the identity module, implemented in infrastructure (ADR-0001)."""

from typing import Protocol

from app.identity.domain.email import Email
from app.shared.domain.language import Language


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def verify(self, password_hash: str, password: str) -> bool: ...

    def verify_dummy(self, password: str) -> None:
        """Spend the same time as a real verification (unknown e-mail, RF-01.4)."""
        ...


class TokenGenerator(Protocol):
    def new_token(self) -> str:
        """Random 256-bit value, URL-safe."""
        ...


class Mailer(Protocol):
    def send_password_reset(self, to: Email, link: str, language: Language) -> None: ...
