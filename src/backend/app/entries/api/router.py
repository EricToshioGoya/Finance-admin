"""Routes of /api/v1/entries (plan: .specify/plans/s3-entries.md, API contract)."""

import datetime as dt
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status

from app.categories.application.service import CategoriesConfig, category_service
from app.entries.api.schemas import (
    EntryCreate,
    EntryListOut,
    EntryOut,
    EntryPatch,
    MoneyOut,
    PeriodOut,
    TotalOut,
)
from app.entries.application.service import EntriesConfig, EntryChanges, EntryService
from app.entries.domain.entry import Entry, EntryKind
from app.entries.domain.period import Period
from app.entries.infrastructure.repository import SqlEntryRepository
from app.identity.api.dependencies import Current
from app.shared.api.deps import Db

router = APIRouter(prefix="/api/v1/entries", tags=["entries"])

MONTH = r"^\d{4}-(0[1-9]|1[0-2])$"


def entries(request: Request, db: Db) -> EntryService:
    categories_config: CategoriesConfig = request.app.state.categories_config
    config: EntriesConfig = request.app.state.entries_config
    return EntryService(SqlEntryRepository(db), category_service(db, categories_config), config)


Entries = Annotated[EntryService, Depends(entries)]


def _month(value: str) -> dt.date:
    return dt.date(int(value[:4]), int(value[5:7]), 1)


def _out(entry: Entry, service: EntryService) -> EntryOut:
    return EntryOut(
        id=entry.id,
        kind=entry.kind,
        amount=MoneyOut.of(entry.amount),
        date=entry.date,
        category_id=entry.category_id,
        description=entry.description,
        scheduled=service.is_scheduled(entry),
    )


@router.get("")
def list_entries(
    current: Current,
    service: Entries,
    from_: Annotated[str | None, Query(alias="from", pattern=MONTH)] = None,
    to: Annotated[str | None, Query(pattern=MONTH)] = None,
    kind: EntryKind | None = None,
    category_id: Annotated[UUID | None, Query(alias="categoryId")] = None,
    cursor: Annotated[str | None, Query(max_length=200)] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> EntryListOut:
    """RF-05.5, RF-06.5, RB-17: entries of the period, newest first, with totals per currency."""
    period = None
    if from_ or to:
        first = _month(from_ or to or "")
        period = Period.of_months(first, _month(to) if to else first)
    page = service.list_entries(
        current.workspace.id,
        period=period,
        kind=kind,
        category_id=category_id,
        cursor=cursor,
        limit=limit,
    )
    return EntryListOut(
        items=[_out(e, service) for e in page.items],
        next_cursor=page.next_cursor,
        totals=[TotalOut(kind=t.kind, amount=MoneyOut.of(t.amount)) for t in page.totals],
        period=PeriodOut.model_validate(
            {"from": page.period.first.strftime("%Y-%m"), "to": page.period.last.strftime("%Y-%m")}
        ),
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_entry(body: EntryCreate, current: Current, service: Entries) -> EntryOut:
    """RF-05.1, RF-05.4, RF-06.1, RF-06.4, RB-01, RB-02, RB-05."""
    entry = service.create(
        current.workspace.id,
        kind=body.kind,
        amount=body.amount.to_money(),
        date=body.date,
        category_id=body.category_id,
        description=body.description,
    )
    return _out(entry, service)


@router.get("/{entry_id}")
def get_entry(entry_id: UUID, current: Current, service: Entries) -> EntryOut:
    """RB-03: an entry of another workspace is not found."""
    return _out(service.get(current.workspace.id, entry_id), service)


@router.patch("/{entry_id}")
def update_entry(entry_id: UUID, body: EntryPatch, current: Current, service: Entries) -> EntryOut:
    """RF-05.2, RF-06.2, RB-05."""
    changes = EntryChanges(
        amount=body.amount.to_money() if body.amount else None,
        date=body.date,
        category_id=body.category_id,
        description=body.description,
        clear_description=body.clears_description,
    )
    return _out(service.update(current.workspace.id, entry_id, changes), service)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(entry_id: UUID, current: Current, service: Entries) -> Response:
    """RF-05.3, RF-06.3."""
    service.delete(current.workspace.id, entry_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
