"""SQLAlchemy repository for entries; every method is scoped by workspace (RB-03)."""

from uuid import UUID

from sqlalchemy import ColumnElement, and_, delete, func, or_, select, update
from sqlalchemy.orm import Session as DbSession

from app.entries.domain.entry import Entry, EntryKind
from app.entries.domain.ports import EntryFilter, Position, Total
from app.entries.infrastructure.models import EntryRow
from app.shared.domain.money import Currency, Money


def _to_domain(row: EntryRow) -> Entry:
    return Entry(
        id=row.id,
        workspace_id=row.workspace_id,
        kind=EntryKind(row.kind),
        category_id=row.category_id,
        amount=Money(row.amount, Currency(row.currency)),
        date=row.date,
        description=row.description,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _where(workspace_id: UUID, where: EntryFilter) -> list[ColumnElement[bool]]:
    conditions = [
        EntryRow.workspace_id == workspace_id,
        EntryRow.date >= where.period.starts_on,
        EntryRow.date < where.period.ends_before,
    ]
    if where.kind is not None:
        conditions.append(EntryRow.kind == where.kind.value)
    if where.category_id is not None:
        conditions.append(EntryRow.category_id == where.category_id)
    return conditions


class SqlEntryRepository:
    def __init__(self, db: DbSession) -> None:
        self._db = db

    def _row(self, workspace_id: UUID, entry_id: UUID) -> EntryRow | None:
        return self._db.scalar(
            select(EntryRow).where(EntryRow.workspace_id == workspace_id, EntryRow.id == entry_id)
        )

    def get(self, workspace_id: UUID, entry_id: UUID) -> Entry | None:
        row = self._row(workspace_id, entry_id)
        return _to_domain(row) if row else None

    def add(self, entry: Entry) -> None:
        self._db.add(
            EntryRow(
                id=entry.id,
                workspace_id=entry.workspace_id,
                kind=entry.kind.value,
                category_id=entry.category_id,
                amount=entry.amount.amount,
                currency=entry.amount.currency.value,
                date=entry.date,
                description=entry.description,
                created_at=entry.created_at,
                updated_at=entry.updated_at,
            )
        )
        self._db.flush()

    def save(self, entry: Entry) -> None:
        row = self._row(entry.workspace_id, entry.id)
        if row is None:  # pragma: no cover - the service loads the entry first
            raise LookupError(entry.id)
        row.category_id = entry.category_id
        row.amount = entry.amount.amount
        row.currency = entry.amount.currency.value
        row.date = entry.date
        row.description = entry.description
        row.updated_at = entry.updated_at
        self._db.flush()

    def delete(self, entry: Entry) -> None:
        self._db.execute(
            delete(EntryRow).where(
                EntryRow.workspace_id == entry.workspace_id, EntryRow.id == entry.id
            )
        )

    def page(
        self, workspace_id: UUID, where: EntryFilter, after: Position | None, limit: int
    ) -> list[Entry]:
        query = select(EntryRow).where(*_where(workspace_id, where))
        if after is not None:  # keyset: strictly after the last listed (date, id)
            query = query.where(
                or_(
                    EntryRow.date < after.date,
                    and_(EntryRow.date == after.date, EntryRow.id < after.id),
                )
            )
        query = query.order_by(EntryRow.date.desc(), EntryRow.id.desc()).limit(limit)
        return [_to_domain(row) for row in self._db.scalars(query)]

    def totals(self, workspace_id: UUID, where: EntryFilter) -> list[Total]:
        query = (
            select(EntryRow.kind, EntryRow.currency, func.sum(EntryRow.amount))
            .where(*_where(workspace_id, where))
            .group_by(EntryRow.kind, EntryRow.currency)
            .order_by(EntryRow.kind, EntryRow.currency)
        )
        return [
            Total(EntryKind(kind), Money(amount, Currency(currency)))
            for kind, currency, amount in self._db.execute(query)
        ]

    def count_by_category(self, workspace_id: UUID, category_id: UUID) -> int:
        count = self._db.scalar(
            select(func.count())
            .select_from(EntryRow)
            .where(EntryRow.workspace_id == workspace_id, EntryRow.category_id == category_id)
        )
        return int(count or 0)

    def reassign(self, workspace_id: UUID, source_id: UUID, target_id: UUID) -> int:
        result = self._db.execute(
            update(EntryRow)
            .where(EntryRow.workspace_id == workspace_id, EntryRow.category_id == source_id)
            .values(category_id=target_id)
        )
        return int(result.rowcount)  # type: ignore[attr-defined]
