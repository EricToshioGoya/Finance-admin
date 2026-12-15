from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from app.categories.application.service import CategoriesConfig, CategoryChanges, CategoryService
from app.categories.domain.category import Category
from app.categories.domain.defaults import default_categories
from app.categories.domain.errors import (
    CategoryArchivedError,
    CategoryInUseError,
    CategoryKindMismatchError,
    CategoryNotFoundError,
)
from app.entries.application.service import (
    EntriesConfig,
    EntryCategoryUsage,
    EntryChanges,
    EntryService,
)
from app.entries.domain.entry import Entry, EntryKind
from app.entries.domain.errors import CursorInvalidError, EntryNotFoundError
from app.entries.domain.period import Period
from app.shared.domain.clock import FixedClock
from app.shared.domain.language import Language
from app.shared.domain.money import Currency, Money
from tests.unit.categories.fakes import InMemoryCategoryRepository
from tests.unit.entries.fakes import InMemoryEntryRepository

NOW = datetime(2026, 12, 15, 12, tzinfo=UTC)
TODAY = NOW.date()
INCOME, EXPENSE = EntryKind.INCOME, EntryKind.EXPENSE


def brl(amount: str) -> Money:
    return Money(Decimal(amount), Currency.BRL)


class World:
    def __init__(self) -> None:
        self.entries = InMemoryEntryRepository()
        category_repo = InMemoryCategoryRepository()
        config = CategoriesConfig(clock=FixedClock(NOW))
        self.categories = CategoryService(category_repo, config, [EntryCategoryUsage(self.entries)])
        self.service = EntryService(self.entries, self.categories, EntriesConfig(FixedClock(NOW)))
        self.ws = uuid4()
        for category in default_categories(self.ws, Language.EN_US, NOW):
            category_repo.add(category)

    def category(self, name: str) -> Category:
        return next(c for c in self.categories.list_categories(self.ws) if c.name == name)

    def archive(self, name: str) -> None:
        self.categories.update(self.ws, self.category(name).id, CategoryChanges(archived=True))

    def add(self, kind: EntryKind, category: str, day: date, amount: str = "10") -> Entry:
        return self.service.create(
            self.ws, kind=kind, amount=brl(amount), date=day, category_id=self.category(category).id
        )


@pytest.fixture
def world() -> World:
    return World()


def test_rf_05_1_create_income_entry(world: World) -> None:
    entry = world.add(INCOME, "Salary", TODAY, "5000.5")
    assert world.service.get(world.ws, entry.id).amount == brl("5000.50")


def test_rf_06_1_create_expense_entry_with_description(world: World) -> None:
    entry = world.service.create(
        world.ws,
        kind=EXPENSE,
        amount=Money(Decimal("12.30"), Currency.USD),
        date=TODAY,
        category_id=world.category("Food").id,
        description="  Lunch ",
    )
    stored = world.service.get(world.ws, entry.id)
    assert (stored.amount.currency, stored.description) == (Currency.USD, "Lunch")


def test_rf_05_4_archived_income_source_rejected(world: World) -> None:
    world.archive("Salary")
    with pytest.raises(CategoryArchivedError) as error:
        world.add(INCOME, "Salary", TODAY)
    assert error.value.field_errors == {"categoryId": "categories.archived"}
    assert world.entries.rows == {}


def test_rf_06_4_archived_expense_category_rejected(world: World) -> None:
    world.archive("Food")
    with pytest.raises(CategoryArchivedError):
        world.add(EXPENSE, "Food", TODAY)


def test_rf_06_4_category_of_the_other_kind_rejected(world: World) -> None:
    with pytest.raises(CategoryKindMismatchError) as error:
        world.add(EXPENSE, "Salary", TODAY)
    assert error.value.field_errors == {"categoryId": "categories.kind_mismatch"}


def test_rb_03_category_of_another_workspace_not_found(world: World) -> None:
    other = World()
    with pytest.raises(CategoryNotFoundError):
        world.service.create(
            world.ws,
            kind=EXPENSE,
            amount=brl("1"),
            date=TODAY,
            category_id=other.category("Food").id,
        )


def test_rb_03_entry_of_another_workspace_not_found(world: World) -> None:
    entry = world.add(EXPENSE, "Food", TODAY)
    for call in (
        lambda: world.service.get(uuid4(), entry.id),
        lambda: world.service.update(uuid4(), entry.id, EntryChanges(amount=brl("1"))),
        lambda: world.service.delete(uuid4(), entry.id),
    ):
        with pytest.raises(EntryNotFoundError):
            call()
    assert world.service.get(world.ws, entry.id).amount == brl("10")


def test_rf_06_2_edit_expense_entry(world: World) -> None:
    entry = world.add(EXPENSE, "Food", TODAY)
    world.service.update(
        world.ws,
        entry.id,
        EntryChanges(
            amount=brl("7.25"), category_id=world.category("Health").id, description="Pharmacy"
        ),
    )
    stored = world.service.get(world.ws, entry.id)
    assert (stored.amount, stored.category_id, stored.description) == (
        brl("7.25"),
        world.category("Health").id,
        "Pharmacy",
    )


def test_rb_05_edit_keeps_archived_category(world: World) -> None:
    entry = world.add(EXPENSE, "Food", TODAY)
    world.archive("Food")
    world.service.update(
        world.ws, entry.id, EntryChanges(amount=brl("11"), category_id=entry.category_id)
    )
    assert world.service.get(world.ws, entry.id).amount == brl("11")


def test_rb_05_edit_to_archived_category_rejected(world: World) -> None:
    entry = world.add(EXPENSE, "Food", TODAY)
    world.archive("Health")
    with pytest.raises(CategoryArchivedError):
        world.service.update(
            world.ws, entry.id, EntryChanges(category_id=world.category("Health").id)
        )
    assert world.service.get(world.ws, entry.id).category_id == world.category("Food").id


def test_rf_05_3_delete_income_entry(world: World) -> None:
    entry = world.add(INCOME, "Salary", TODAY)
    world.service.delete(world.ws, entry.id)
    with pytest.raises(EntryNotFoundError):
        world.service.get(world.ws, entry.id)


def test_rf_05_5_list_of_period_newest_first_with_cursor(world: World) -> None:
    days = [date(2026, 12, d) for d in (3, 20, 9, 9, 31)]
    for day in days:
        world.add(INCOME, "Salary", day)
    world.add(INCOME, "Salary", date(2026, 11, 30))  # outside the default period
    world.add(EXPENSE, "Food", date(2026, 12, 10))  # other kind

    first = world.service.list_entries(world.ws, kind=INCOME, limit=3)
    second = world.service.list_entries(world.ws, kind=INCOME, limit=3, cursor=first.next_cursor)

    listed = [e.date for e in first.items + second.items]
    assert listed == sorted(days, reverse=True)
    assert first.next_cursor is not None and second.next_cursor is None
    assert first.period == Period.month_of(TODAY)
    ids = [e.id for e in first.items + second.items]
    assert len(set(ids)) == 5


def test_rf_06_5_list_filters_by_category_and_reports_totals_per_currency(world: World) -> None:
    world.add(EXPENSE, "Food", TODAY, "10.10")
    world.add(EXPENSE, "Food", TODAY, "0.20")
    world.service.create(
        world.ws,
        kind=EXPENSE,
        amount=Money(Decimal("3"), Currency.EUR),
        date=TODAY,
        category_id=world.category("Food").id,
    )
    world.add(EXPENSE, "Health", TODAY, "99")
    page = world.service.list_entries(world.ws, category_id=world.category("Food").id)
    assert len(page.items) == 3
    totals = {(t.kind, t.amount.currency): t.amount.amount for t in page.totals}
    assert totals == {
        (EXPENSE, Currency.BRL): Decimal("10.30"),
        (EXPENSE, Currency.EUR): Decimal("3.00"),
    }


def test_rf_05_6_scheduled_uses_the_injected_clock(world: World) -> None:
    future = world.add(INCOME, "Salary", date(2026, 12, 16))
    present = world.add(INCOME, "Salary", TODAY)
    assert world.service.is_scheduled(future)
    assert not world.service.is_scheduled(present)


def test_invalid_cursor_rejected(world: World) -> None:
    with pytest.raises(CursorInvalidError):
        world.service.list_entries(world.ws, cursor="not-a-cursor")


def test_rf_04_2_category_with_entries_cannot_be_deleted(world: World) -> None:
    world.add(EXPENSE, "Food", TODAY)
    with pytest.raises(CategoryInUseError):
        world.categories.delete(world.ws, world.category("Food").id)


def test_rf_04_3_moving_records_moves_entries(world: World) -> None:
    entry = world.add(EXPENSE, "Food", TODAY)
    target: UUID = world.category("Health").id
    assert world.categories.move_records(world.ws, world.category("Food").id, target) == 1
    assert world.service.get(world.ws, entry.id).category_id == target


@pytest.mark.parametrize("limit", [0, 201])
def test_page_size_out_of_range_rejected(world: World, limit: int) -> None:
    with pytest.raises(ValueError, match="limit"):
        world.service.list_entries(world.ws, limit=limit)
