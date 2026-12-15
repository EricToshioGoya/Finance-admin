"""User: identity and preferences of a person (domain model)."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.identity.domain.email import Email
from app.shared.domain.language import Language
from app.shared.domain.theme import Theme


@dataclass(slots=True)
class User:
    id: UUID
    email: Email
    password_hash: str
    language: Language
    created_at: datetime
    theme: Theme | None = None  # None: follow the operating system (RF-19.3)

    def change_preferences(self, *, language: Language | None, theme: Theme | None) -> None:
        """RF-17.3, RF-19.2: change only the preferences given."""
        if language is not None:
            self.language = language
        if theme is not None:
            self.theme = theme

    def change_password_hash(self, new_hash: str) -> None:
        self.password_hash = new_hash
