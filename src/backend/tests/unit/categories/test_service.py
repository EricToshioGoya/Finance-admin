from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from app.categories.application.service import CategoriesConfig, CategoryChanges, CategoryService
from app.categories.domain.category import Category, CategoryColor, CategoryIcon, CategoryKind
from app.categories.domain.defaults import default_categories
from app.categories.domain.errors import (
    CategoryArchivedError,
    CategoryInUseError,
    CategoryKindMismatchError,
    CategoryNameTakenError,
    CategoryNotFoundError,
    CategoryOrderMismatchError,
    SameCategoryError,
)
from app.shared.domain.clock import FixedClock
from app.shared.domain.language import Language
from tests.unit.categories.fakes import FakeUsage, InMemoryCategoryRepository

NOW = datetime(2026, 12, 11, 12, tzinfo=UTC)
EXPENSE = CategoryKind.EXPENSE_CATEGORY
INCOME = CategoryKind.INCOME_SOURCE


class World:
    def __init__(self) -> None:
        self.repo = InMemoryCategoryRepository()
        self.usage = FakeUsage()
        self.service = CategoryService(
            self.repo, CategoriesConfig(clock=FixedClock(NOW), usages=[self.usage])
        )
        self.workspace_id = uuid4()
        for category in default_categories(self.workspace_id, Language.EN_US, NOW):
            self.repo.add(category)

    def named(self, name: str) -> Category:
        return next(c for c in self.service.list_categories(self.workspace_id) if c.name == name)

    def of_kind(self, kind: CategoryKind) -> list[Category]:
        return [c for c in self.service.list_categories(self.workspace_id) if c.kind is kind]


@pytest.fixture
def world() -> World:
    return World()


def test_rf_02_1_create_persists_category(world: World) -> None:
    created = world.service.create(
        world.workspace_id, name="Pets", kind=EXPENSE, icon=CategoryIcon.HEART_PULSE
    )
    stored = world.repo.get(world.workspace_id, created.id)
    assert stored is not None
    assert (stored.name, stored.kind, stored.archived) == ("Pets", EXPENSE, False)
    assert (stored.icon, stored.color) == (CategoryIcon.HEART_PULSE, CategoryColor.SLATE)
    assert stored.created_at == NOW


def test_rb_24_new_category_goes_to_end_of_kind(world: World) -> None:
    last = max(c.position for c in world.of_kind(EXPENSE))
    created = world.service.create(world.workspace_id, name="Pets", kind=EXPENSE)
    assert created.position == last + 1
    assert world.of_kind(EXPENSE)[-1].id == created.id


def test_rb_04_duplicate_name_in_kind_rejected(world: World) -> None:
    with pytest.raises(CategoryNameTakenError):
        world.service.create(world.workspace_id, name="  food ", kind=EXPENSE)
    with pytest.raises(CategoryNameTakenError):
        world.service.update(
            world.workspace_id, world.named("Health").id, CategoryChanges(name="FOOD")
        )


def test_rb_04_same_name_allowed_in_other_kind_or_workspace(world: World) -> None:
    world.service.create(world.workspace_id, name="Food", kind=INCOME)
    world.service.create(uuid4(), name="Food", kind=EXPENSE)
    # Renaming to its own name with another case is not a conflict.
    food = world.named("Food")
    assert world.service.update(world.workspace_id, food.id, CategoryChanges(name="FOOD")).name


def test_rf_02_2_rename_keeps_identifier(world: World) -> None:
    food = world.named("Food")
    renamed = world.service.update(world.workspace_id, food.id, CategoryChanges(name="Groceries"))
    assert renamed.id == food.id
    assert world.named("Groceries").id == food.id


def test_rf_02_3_archived_category_not_usable_for_new_records(world: World) -> None:
    food = world.named("Food")
    world.service.update(world.workspace_id, food.id, CategoryChanges(archived=True))
    assert world.named("Food").archived
    with pytest.raises(CategoryArchivedError) as error:
        world.service.ensure_usable_for_new_record(world.workspace_id, food.id, EXPENSE, "category")
    assert error.value.field_errors == {"category": "categories.archived"}


def test_rf_02_3_archive_keeps_linked_records(world: World) -> None:
    food = world.named("Food")
    world.usage.link(food.id, "lunch")
    world.service.update(world.workspace_id, food.id, CategoryChanges(archived=True))
    assert world.usage.count_linked(world.workspace_id, food.id) == 1


def test_rf_02_4_unarchived_category_usable_again(world: World) -> None:
    food = world.named("Food")
    world.service.update(world.workspace_id, food.id, CategoryChanges(archived=True))
    world.service.update(world.workspace_id, food.id, CategoryChanges(archived=False))
    usable = world.service.ensure_usable_for_new_record(
        world.workspace_id, food.id, EXPENSE, "category"
    )
    assert usable.id == food.id


def test_rb_05_new_record_needs_category_of_expected_kind(world: World) -> None:
    with pytest.raises(CategoryKindMismatchError):
        world.service.ensure_usable_for_new_record(
            world.workspace_id, world.named("Salary").id, EXPENSE, "category"
        )
    with pytest.raises(CategoryNotFoundError):
        world.service.ensure_usable_for_new_record(world.workspace_id, uuid4(), EXPENSE, "x")


def test_rf_02_5_list_grouped_by_kind_in_user_order(world: World) -> None:
    kinds = [c.kind for c in world.service.list_categories(world.workspace_id)]
    assert kinds == sorted(kinds, key=list(CategoryKind).index)
    for kind in CategoryKind:
        positions = [c.position for c in world.of_kind(kind)]
        assert positions == sorted(positions)


def test_rf_02_6_reorder_kind_keeps_order(world: World) -> None:
    ids = [c.id for c in world.of_kind(EXPENSE)]
    world.service.update(world.workspace_id, ids[0], CategoryChanges(archived=True))
    new_order = list(reversed(ids))
    world.service.reorder(world.workspace_id, EXPENSE, new_order)
    assert [c.id for c in world.of_kind(EXPENSE)] == new_order
    assert [c.position for c in world.of_kind(EXPENSE)] == list(range(len(ids)))


@pytest.mark.parametrize("change", ["missing", "extra", "repeated", "other_kind"])
def test_rf_02_6_reorder_requires_every_category_of_the_kind(world: World, change: str) -> None:
    ids = [c.id for c in world.of_kind(EXPENSE)]
    bad: dict[str, list[UUID]] = {
        "missing": ids[1:],
        "extra": [*ids, uuid4()],
        "repeated": [*ids[1:], ids[1]],
        "other_kind": [*ids[1:], world.named("Salary").id],
    }
    with pytest.raises(CategoryOrderMismatchError):
        world.service.reorder(world.workspace_id, EXPENSE, bad[change])


def test_rf_02_7_choose_icon_and_color(world: World) -> None:
    food = world.named("Food")
    world.service.update(
        world.workspace_id,
        food.id,
        CategoryChanges(icon=CategoryIcon.SHOPPING_CART, color=CategoryColor.GREEN),
    )
    stored = world.named("Food")
    assert (stored.icon, stored.color) == (CategoryIcon.SHOPPING_CART, CategoryColor.GREEN)


def test_rf_03_2_default_category_renamed_archived_deleted(world: World) -> None:
    salary = world.named("Salary")
    world.service.update(
        world.workspace_id, salary.id, CategoryChanges(name="Wages", archived=True)
    )
    assert world.named("Wages").archived
    world.service.delete(world.workspace_id, salary.id)
    assert world.repo.get(world.workspace_id, salary.id) is None


def test_rf_04_1_delete_category_without_records(world: World) -> None:
    food = world.named("Food")
    world.service.delete(world.workspace_id, food.id)
    assert food.id not in {c.id for c in world.service.list_categories(world.workspace_id)}


def test_rf_04_2_delete_with_linked_records_refused(world: World) -> None:
    food = world.named("Food")
    world.usage.link(food.id, "lunch", "dinner")
    with pytest.raises(CategoryInUseError):
        world.service.delete(world.workspace_id, food.id)
    # The ways out offered to the user: archive or move the records.
    world.service.update(world.workspace_id, food.id, CategoryChanges(archived=True))
    assert world.named("Food").archived


def test_rb_05_category_with_records_cannot_be_deleted(world: World) -> None:
    food = world.named("Food")
    world.usage.link(food.id, "lunch")
    with pytest.raises(CategoryInUseError):
        world.service.delete(world.workspace_id, food.id)
    assert world.repo.get(world.workspace_id, food.id) is not None


def test_rf_04_3_move_records_reassigns_all(world: World) -> None:
    food, leisure = world.named("Food"), world.named("Leisure")
    world.usage.link(food.id, "lunch", "dinner")
    world.usage.link(leisure.id, "cinema")
    moved = world.service.move_records(world.workspace_id, food.id, leisure.id)
    assert moved == 2
    assert world.usage.records[leisure.id] == ["cinema", "lunch", "dinner"]
    world.service.delete(world.workspace_id, food.id)  # now without records (RF-04.1)


def test_rf_04_3_move_without_usages_moves_nothing() -> None:
    repo = InMemoryCategoryRepository()
    service = CategoryService(repo, CategoriesConfig(clock=FixedClock(NOW)))
    workspace_id = uuid4()
    for category in default_categories(workspace_id, Language.EN_US, NOW):
        repo.add(category)
    food, leisure = (
        next(c for c in repo.find(workspace_id) if c.name == n) for n in ("Food", "Leisure")
    )
    assert service.move_records(workspace_id, food.id, leisure.id) == 0


def test_rb_06_move_only_within_same_kind(world: World) -> None:
    food = world.named("Food")
    world.usage.link(food.id, "lunch")
    with pytest.raises(CategoryKindMismatchError) as error:
        world.service.move_records(world.workspace_id, food.id, world.named("Salary").id)
    assert error.value.field_errors == {"targetId": "categories.kind_mismatch"}
    assert world.usage.count_linked(world.workspace_id, food.id) == 1


def test_rb_05_move_refused_to_archived_or_same_category(world: World) -> None:
    food, leisure = world.named("Food"), world.named("Leisure")
    with pytest.raises(SameCategoryError):
        world.service.move_records(world.workspace_id, food.id, food.id)
    world.service.update(world.workspace_id, leisure.id, CategoryChanges(archived=True))
    with pytest.raises(CategoryArchivedError):
        world.service.move_records(world.workspace_id, food.id, leisure.id)


def test_rb_03_other_workspace_category_not_found(world: World) -> None:
    food = world.named("Food")
    other = uuid4()
    with pytest.raises(CategoryNotFoundError):
        world.service.update(other, food.id, CategoryChanges(name="Mine"))
    with pytest.raises(CategoryNotFoundError):
        world.service.delete(other, food.id)
    with pytest.raises(CategoryNotFoundError) as error:
        world.service.move_records(world.workspace_id, food.id, uuid4())
    assert error.value.field_errors == {"targetId": "categories.not_found"}


def test_update_with_no_changes_keeps_category(world: World) -> None:
    food = world.named("Food")
    assert world.service.update(world.workspace_id, food.id, CategoryChanges()) == food
