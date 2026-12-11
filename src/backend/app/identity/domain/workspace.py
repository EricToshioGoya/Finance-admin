"""Workspace: financial space that owns every record (RB-03, RB-20)."""

from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum
from uuid import UUID

from app.identity.domain.errors import WorkspaceAccessDeniedError
from app.shared.domain.money import Currency, Money


class WorkspaceType(StrEnum):
    PERSONAL = "personal"  # the only type in the alpha; Business comes later


@dataclass(slots=True)
class Workspace:
    id: UUID
    owner_id: UUID
    type: WorkspaceType
    base_currency: Currency
    opening_cash_balance: Money
    opening_date: date
    created_at: datetime

    def __post_init__(self) -> None:
        if self.opening_cash_balance.currency != self.base_currency:
            raise ValueError("Opening cash balance must be in the base currency")

    def ensure_owns(self, record_workspace_id: UUID) -> None:
        """RB-03: a session only reaches records of its own workspace."""
        ensure_same_workspace(self.id, record_workspace_id)


def ensure_same_workspace(session_workspace_id: UUID, record_workspace_id: UUID) -> None:
    if session_workspace_id != record_workspace_id:
        raise WorkspaceAccessDeniedError
