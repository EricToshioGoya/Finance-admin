"""Default categories created with a workspace (RF-03.1, Appendix A of the requirements)."""

from datetime import datetime
from typing import NamedTuple
from uuid import UUID, uuid4

from app.categories.domain.category import Category, CategoryColor, CategoryIcon, CategoryKind
from app.shared.domain.language import Language


class Default(NamedTuple):
    en_us: str
    pt_br: str
    icon: CategoryIcon
    color: CategoryColor


# Per kind, in display order. Source: docs/02-requirements.md, Appendices A (names) and B
# (appearance).
DEFAULTS: dict[CategoryKind, list[Default]] = {
    CategoryKind.INCOME_SOURCE: [
        Default("Salary", "Salário", CategoryIcon.WALLET, CategoryColor.GREEN),
        Default("Rental income", "Aluguel", CategoryIcon.HOME, CategoryColor.TEAL),
        Default("Dividends", "Dividendos", CategoryIcon.COINS, CategoryColor.CYAN),
        Default(
            "Other income", "Outras receitas", CategoryIcon.MORE_HORIZONTAL, CategoryColor.SLATE
        ),
    ],
    CategoryKind.EXPENSE_CATEGORY: [
        Default("Income tax", "Imposto de renda", CategoryIcon.LANDMARK, CategoryColor.RED),
        Default("Housing", "Moradia", CategoryIcon.HOME, CategoryColor.ORANGE),
        Default("Food", "Alimentação", CategoryIcon.UTENSILS, CategoryColor.AMBER),
        Default("Transportation", "Transporte", CategoryIcon.CAR, CategoryColor.BLUE),
        Default("Health", "Saúde", CategoryIcon.HEART_PULSE, CategoryColor.PINK),
        Default("Education", "Educação", CategoryIcon.GRADUATION_CAP, CategoryColor.INDIGO),
        Default("Leisure", "Lazer", CategoryIcon.GAMEPAD, CategoryColor.VIOLET),
        Default("Interest", "Juros", CategoryIcon.PERCENT, CategoryColor.BROWN),
        Default(
            "Other expenses", "Outras despesas", CategoryIcon.MORE_HORIZONTAL, CategoryColor.SLATE
        ),
    ],
    CategoryKind.INVESTMENT_TYPE: [
        Default(
            "Fixed income (CDB)", "Renda fixa (CDB)", CategoryIcon.PIGGY_BANK, CategoryColor.GREEN
        ),
        Default("Treasury bonds", "Tesouro Direto", CategoryIcon.LANDMARK, CategoryColor.BLUE),
        Default("Stocks", "Ações", CategoryIcon.TRENDING_UP, CategoryColor.INDIGO),
        Default("REITs", "FIIs", CategoryIcon.BUILDING, CategoryColor.TEAL),
        Default("Funds", "Fundos", CategoryIcon.CHART_PIE, CategoryColor.VIOLET),
        Default("Crypto", "Cripto", CategoryIcon.BITCOIN, CategoryColor.AMBER),
        Default(
            "Other investments",
            "Outros investimentos",
            CategoryIcon.MORE_HORIZONTAL,
            CategoryColor.SLATE,
        ),
    ],
    CategoryKind.LIABILITY_TYPE: [
        Default("Mortgage", "Financiamento imobiliário", CategoryIcon.HOME, CategoryColor.RED),
        Default(
            "Vehicle financing", "Financiamento de veículo", CategoryIcon.CAR, CategoryColor.ORANGE
        ),
        Default(
            "Personal loan", "Empréstimo pessoal", CategoryIcon.CREDIT_CARD, CategoryColor.PINK
        ),
        Default(
            "Other liabilities", "Outras dívidas", CategoryIcon.MORE_HORIZONTAL, CategoryColor.SLATE
        ),
    ],
}


def default_categories(workspace_id: UUID, language: Language, now: datetime) -> list[Category]:
    """Categories stored with names in the user's language; afterwards they are ordinary."""
    return [
        Category(
            id=uuid4(),
            workspace_id=workspace_id,
            kind=kind,
            name=default.en_us if language is Language.EN_US else default.pt_br,
            position=position,
            archived=False,
            created_at=now,
            icon=default.icon,
            color=default.color,
        )
        for kind, entries in DEFAULTS.items()
        for position, default in enumerate(entries)
    ]
