"""Password hashing (argon2id, SEC-01) and random tokens (SEC-02, SEC-06)."""

import secrets

from argon2 import PasswordHasher as Argon2
from argon2.exceptions import InvalidHashError, VerificationError


class Argon2PasswordHasher:
    def __init__(self) -> None:
        self._argon = Argon2()  # argon2id with the RFC 9106 low-memory profile
        self._dummy_hash = self._argon.hash("dummy password for timing")

    def hash(self, password: str) -> str:
        return self._argon.hash(password)

    def verify(self, password_hash: str, password: str) -> bool:
        try:
            return self._argon.verify(password_hash, password)
        except (VerificationError, InvalidHashError):
            return False

    def verify_dummy(self, password: str) -> None:
        self.verify(self._dummy_hash, password)


class SecretsTokenGenerator:
    def new_token(self) -> str:
        return secrets.token_urlsafe(32)  # 256 bits
