"""Application services of the entries module (plan: .specify/plans/s3-entries.md).

Each public method runs inside the caller's transaction and is scoped by the workspace of the
session (RB-03). Categories are used only through `categories/application` (rule 10).
"""

import datetime as dt
from dataclasses import dataclass
from uuid import UUID, uuid4

from sqlalchemy.orm import Session as DbSession

from app.categories.application.service import CategoryKind, CategoryService
from app.entries.application.cursor import decode_cursor, encode_cursor
from app.entries.domain.entry import Entry, EntryKind
from app.entries.domain.errors import EntryNotFoundError
from app.entries.domain.period import Period
from app.entries.domain.ports import EntryFilter, EntryRepository, Position, Total
from app.entries.infrastructure.repository import SqlEntryRepository
from app.shared.domain.clock import Clock
from app.shared.domain.money import Money

__all__ = [
    "EntriesConfig",
    "EntryCategoryUsage",
    "EntryChanges",
    "EntryPage",
    "EntryService",
    "entry_category_usage",
]

MAX_PAGE_SIZE = 200

# Domain model, association 9: the category kind must match the entry kind.
CATEGORY_KIND = {
    EntryKind.INCOME: CategoryKind.INCOME_SOURCE,
    EntryKind.EXPENSE: CategoryKind.EXPENSE_CATEGORY,
}
CATEGORY_FIELD = "categoryId"


@dataclass(frozen=True, slots=True)
class EntriesConfig:
    clock: Clock


@dataclass(frozen=True, slots=True)
class EntryChanges:
    """Partial update; `None` keeps the current value. The kind cannot change."""

    amount: Money | None = None
    date: dt.date | None = None
    category_id: UUID | None = None
    description: str | None = None
    clear_description: bool = False


@dataclass(frozen=True, slots=True)
class EntryPage:
    items: list[Entry]
    next_cursor: str | None
    totals: list[Total]
    period: Period


class EntryService:
    def __init__(
        self, repository: EntryRepository, categories: CategoryService, config: EntriesConfig
    ) -> None:
        self._repo = repository
        self._categories = categories
        self._clock = config.clock

    # RB-17: today comes from the injected clock.
    def is_scheduled(self, entry: Entry) -> bool:
        return entry.is_scheduled(self._clock.today())

    # RF-05.1, RF-05.4, RF-06.1, RF-06.4, RB-01, RB-02, RB-05
    def create(
        self,
        workspace_id: UUID,
        *,
        kind: EntryKind,
        amount: Money,
        date: dt.date,
        category_id: UUID,
        description: str | None = None,
    ) -> Entry:
        entry = Entry.create(
            id=uuid4(),
            workspace_id=workspace_id,
            kind=kind,
            category_id=category_id,
            amount=amount,
            date=date,
            description=description,
            now=self._clock.now(),
        )
        self._categories.ensure_usable_for_new_record(
            workspace_id, category_id, CATEGORY_KIND[kind], CATEGORY_FIELD
        )
        self._repo.add(entry)
        return entry

    def get(self, workspace_id: UUID, entry_id: UUID) -> Entry:
        entry = self._repo.get(workspace_id, entry_id)
        if entry is None:
            raise EntryNotFoundError
        return entry

    # RF-05.2, RF-06.2, RB-05: keeping an archived category is allowed; choosing one is not.
    def update(self, workspace_id: UUID, entry_id: UUID, changes: EntryChanges) -> Entry:
        entry = self.get(workspace_id, entry_id)
        if changes.category_id is not None and changes.category_id != entry.category_id:
            self._categories.ensure_usable_for_new_record(
                workspace_id, changes.category_id, CATEGORY_KIND[entry.kind], CATEGORY_FIELD
            )
        entry.edit(
            amount=changes.amount,
            date=changes.date,
            category_id=changes.category_id,
            description=changes.description,
            clear_description=changes.clear_description,
            now=self._clock.now(),
        )
        self._repo.save(entry)
        return entry

    # RF-05.3, RF-06.3
    def delete(self, workspace_id: UUID, entry_id: UUID) -> None:
        self._repo.delete(self.get(workspace_id, entry_id))

    # RF-05.5, RF-06.5: newest first; the period defaults to the current month (RF-16.1).
    def list_entries(
        self,
        workspace_id: UUID,
        *,
        period: Period | None = None,
        kind: EntryKind | None = None,
        category_id: UUID | None = None,
        cursor: str | None = None,
        limit: int = 50,
    ) -> EntryPage:
        if not 1 <= limit <= MAX_PAGE_SIZE:
            raise ValueError("limit out of range")  # guarded by the API
        where = EntryFilter(period or Period.month_of(self._clock.today()), kind, category_id)
        after = decode_cursor(cursor) if cursor else None
        rows = self._repo.page(workspace_id, where, after, limit + 1)
        items = rows[:limit]
        next_cursor = (
            encode_cursor(Position(items[-1].date, items[-1].id)) if len(rows) > limit else None
        )
        return EntryPage(items, next_cursor, self._repo.totals(workspace_id, where), where.period)


class EntryCategoryUsage:
    """RF-04.2, RF-04.3: the entries linked to a category, for the categories module."""

    def __init__(self, repository: EntryRepository) -> None:
        self._repo = repository

    def count_linked(self, workspace_id: UUID, category_id: UUID) -> int:
        return self._repo.count_by_category(workspace_id, category_id)

    def reassign(self, workspace_id: UUID, source_id: UUID, target_id: UUID) -> int:
        return self._repo.reassign(workspace_id, source_id, target_id)


def entry_category_usage(db: DbSession) -> EntryCategoryUsage:
    """`UsageFactory` registered in the categories configuration by the app factory."""
    return EntryCategoryUsage(SqlEntryRepository(db))
