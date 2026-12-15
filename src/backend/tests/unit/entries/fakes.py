"""In-memory fake of the entries repository port."""

from collections import defaultdict
from dataclasses import replace
from decimal import Decimal
from uuid import UUID

from app.entries.domain.entry import Entry, EntryKind
from app.entries.domain.ports import EntryFilter, Position, Total
from app.shared.domain.money import Currency, Money


def _matches(entry: Entry, workspace_id: UUID, where: EntryFilter) -> bool:
    return (
        entry.workspace_id == workspace_id
        and where.period.contains(entry.date)
        and (where.kind is None or entry.kind is where.kind)
        and (where.category_id is None or entry.category_id == where.category_id)
    )


class InMemoryEntryRepository:
    def __init__(self) -> None:
        self.rows: dict[UUID, Entry] = {}

    def get(self, workspace_id: UUID, entry_id: UUID) -> Entry | None:
        row = self.rows.get(entry_id)
        return replace(row) if row and row.workspace_id == workspace_id else None

    def add(self, entry: Entry) -> None:
        self.rows[entry.id] = replace(entry)

    def save(self, entry: Entry) -> None:
        assert entry.id in self.rows
        self.rows[entry.id] = replace(entry)

    def delete(self, entry: Entry) -> None:
        del self.rows[entry.id]

    def page(
        self, workspace_id: UUID, where: EntryFilter, after: Position | None, limit: int
    ) -> list[Entry]:
        rows = sorted(
            (e for e in self.rows.values() if _matches(e, workspace_id, where)),
            key=lambda e: (e.date, e.id),
            reverse=True,
        )
        if after is not None:
            rows = [e for e in rows if (e.date, e.id) < (after.date, after.id)]
        return [replace(e) for e in rows[:limit]]

    def totals(self, workspace_id: UUID, where: EntryFilter) -> list[Total]:
        sums: dict[tuple[EntryKind, Currency], Decimal] = defaultdict(Decimal)
        for e in self.rows.values():
            if _matches(e, workspace_id, where):
                sums[(e.kind, e.amount.currency)] += e.amount.amount
        return [Total(kind, Money(amount, currency)) for (kind, currency), amount in sums.items()]

    def count_by_category(self, workspace_id: UUID, category_id: UUID) -> int:
        return sum(
            1
            for e in self.rows.values()
            if e.workspace_id == workspace_id and e.category_id == category_id
        )

    def reassign(self, workspace_id: UUID, source_id: UUID, target_id: UUID) -> int:
        moved = [
            e
            for e in self.rows.values()
            if e.workspace_id == workspace_id and e.category_id == source_id
        ]
        for e in moved:
            e.category_id = target_id
        return len(moved)
