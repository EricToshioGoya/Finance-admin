"""Ports of the entries module."""

import datetime as dt
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.entries.domain.entry import Entry, EntryKind
from app.entries.domain.period import Period
from app.shared.domain.money import Money


@dataclass(frozen=True, slots=True)
class EntryFilter:
    period: Period
    kind: EntryKind | None = None
    category_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class Position:
    """Keyset position of an entry in the list order (date DESC, id DESC)."""

    date: dt.date
    id: UUID


@dataclass(frozen=True, slots=True)
class Total:
    """Sum of the entries of one kind in one currency (no conversion before S8)."""

    kind: EntryKind
    amount: Money


class EntryRepository(Protocol):
    """Every method is scoped by workspace (RB-03)."""

    def get(self, workspace_id: UUID, entry_id: UUID) -> Entry | None: ...

    def add(self, entry: Entry) -> None: ...

    def save(self, entry: Entry) -> None: ...

    def delete(self, entry: Entry) -> None: ...

    def page(
        self, workspace_id: UUID, where: EntryFilter, after: Position | None, limit: int
    ) -> list[Entry]:
        """Ordered by date and id, newest first; strictly after `after`."""
        ...

    def totals(self, workspace_id: UUID, where: EntryFilter) -> list[Total]: ...

    def count_by_category(self, workspace_id: UUID, category_id: UUID) -> int: ...

    def reassign(self, workspace_id: UUID, source_id: UUID, target_id: UUID) -> int: ...
