"""User: identity and preferences of a person (domain model)."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.identity.domain.email import Email
from app.shared.domain.language import Language


@dataclass(slots=True)
class User:
    id: UUID
    email: Email
    password_hash: str
    language: Language
    created_at: datetime

    def change_password_hash(self, new_hash: str) -> None:
        self.password_hash = new_hash
