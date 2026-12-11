from collections import Counter
from datetime import UTC, datetime
from uuid import uuid4

from app.categories.domain.category import CategoryKind
from app.categories.domain.defaults import default_categories
from app.shared.domain.language import Language

NOW = datetime(2026, 12, 11, tzinfo=UTC)


def test_rf_03_1_default_categories_in_user_language() -> None:
    workspace_id = uuid4()
    pt = default_categories(workspace_id, Language.PT_BR, NOW)
    en = default_categories(workspace_id, Language.EN_US, NOW)
    assert "Alimentação" in {c.name for c in pt}
    assert "Food" in {c.name for c in en}
    assert "Food" not in {c.name for c in pt}
    counts = Counter(c.kind for c in pt)
    assert counts == {
        CategoryKind.INCOME_SOURCE: 4,
        CategoryKind.EXPENSE_CATEGORY: 9,
        CategoryKind.INVESTMENT_TYPE: 7,
        CategoryKind.LIABILITY_TYPE: 4,
    }
    assert all(c.workspace_id == workspace_id and not c.archived for c in pt)


def test_rf_03_1_default_categories_keep_order_and_unique_names_per_kind() -> None:
    categories = default_categories(uuid4(), Language.PT_BR, NOW)
    for kind in CategoryKind:
        of_kind = [c for c in categories if c.kind is kind]
        assert [c.position for c in of_kind] == list(range(len(of_kind)))
        names = [c.name.casefold() for c in of_kind]
        assert len(names) == len(set(names))  # RB-04
