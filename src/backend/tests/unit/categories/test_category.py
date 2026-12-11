from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.categories.domain.category import (
    Category,
    CategoryColor,
    CategoryIcon,
    CategoryKind,
    name_key,
)
from app.categories.domain.defaults import DEFAULTS
from app.categories.domain.errors import CategoryNameInvalidError

NOW = datetime(2026, 12, 11, tzinfo=UTC)


def _category(name: str = "Food") -> Category:
    return Category(
        id=uuid4(),
        workspace_id=uuid4(),
        kind=CategoryKind.EXPENSE_CATEGORY,
        name=name,
        position=0,
        archived=False,
        created_at=NOW,
    )


def test_rf_02_1_create_category_with_name_and_kind() -> None:
    category = _category("  Pets  ")
    assert category.name == "Pets"
    assert category.kind is CategoryKind.EXPENSE_CATEGORY
    assert (category.icon, category.color) == (CategoryIcon.TAG, CategoryColor.SLATE)


@pytest.mark.parametrize("name", ["", "   ", "x" * 41])
def test_rb_04_name_has_1_to_40_characters(name: str) -> None:
    with pytest.raises(CategoryNameInvalidError) as error:
        _category(name)
    assert error.value.field_errors == {"name": "categories.name_invalid"}
    assert _category("x" * 40).name == "x" * 40
    with pytest.raises(CategoryNameInvalidError):
        _category().rename(name)


def test_rb_04_name_key_ignores_case_and_surrounding_spaces() -> None:
    assert name_key("  Food ") == name_key("FOOD")


def test_rf_02_2_rename_changes_name_only() -> None:
    category = _category()
    original_id = category.id
    category.rename(" Groceries ")
    assert (category.id, category.name) == (original_id, "Groceries")


def test_rf_02_3_and_rf_02_4_archive_and_unarchive() -> None:
    category = _category()
    category.archive()
    assert category.archived
    category.unarchive()
    assert not category.archived


def test_rf_02_7_customize_icon_and_color() -> None:
    category = _category()
    category.customize(icon=CategoryIcon.UTENSILS)
    assert (category.icon, category.color) == (CategoryIcon.UTENSILS, CategoryColor.SLATE)
    category.customize(color=CategoryColor.AMBER)
    assert (category.icon, category.color) == (CategoryIcon.UTENSILS, CategoryColor.AMBER)


def test_rf_02_7_palette_has_12_colors_and_24_icons() -> None:
    assert len(CategoryColor) == 12
    assert len(CategoryIcon) == 24


def test_rf_02_7_default_categories_have_appendix_b_appearance() -> None:
    food = next(d for d in DEFAULTS[CategoryKind.EXPENSE_CATEGORY] if d.en_us == "Food")
    assert (food.icon, food.color) == (CategoryIcon.UTENSILS, CategoryColor.AMBER)
