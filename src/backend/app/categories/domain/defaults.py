"""Default categories created with a workspace (RF-03.1, Appendix A of the requirements)."""

from datetime import datetime
from uuid import UUID, uuid4

from app.categories.domain.category import Category, CategoryKind
from app.shared.domain.language import Language

# (en-US, pt-BR) per kind, in display order. Source: docs/02-requirements.md, Appendix A.
DEFAULTS: dict[CategoryKind, list[tuple[str, str]]] = {
    CategoryKind.INCOME_SOURCE: [
        ("Salary", "Salário"),
        ("Rental income", "Aluguel"),
        ("Dividends", "Dividendos"),
        ("Other income", "Outras receitas"),
    ],
    CategoryKind.EXPENSE_CATEGORY: [
        ("Income tax", "Imposto de renda"),
        ("Housing", "Moradia"),
        ("Food", "Alimentação"),
        ("Transportation", "Transporte"),
        ("Health", "Saúde"),
        ("Education", "Educação"),
        ("Leisure", "Lazer"),
        ("Interest", "Juros"),
        ("Other expenses", "Outras despesas"),
    ],
    CategoryKind.INVESTMENT_TYPE: [
        ("Fixed income (CDB)", "Renda fixa (CDB)"),
        ("Treasury bonds", "Tesouro Direto"),
        ("Stocks", "Ações"),
        ("REITs", "FIIs"),
        ("Funds", "Fundos"),
        ("Crypto", "Cripto"),
        ("Other investments", "Outros investimentos"),
    ],
    CategoryKind.LIABILITY_TYPE: [
        ("Mortgage", "Financiamento imobiliário"),
        ("Vehicle financing", "Financiamento de veículo"),
        ("Personal loan", "Empréstimo pessoal"),
        ("Other liabilities", "Outras dívidas"),
    ],
}


def default_categories(workspace_id: UUID, language: Language, now: datetime) -> list[Category]:
    """Categories stored with names in the user's language; afterwards they are ordinary."""
    index = 0 if language is Language.EN_US else 1
    return [
        Category(
            id=uuid4(),
            workspace_id=workspace_id,
            kind=kind,
            name=names[index],
            position=position,
            archived=False,
            created_at=now,
        )
        for kind, entries in DEFAULTS.items()
        for position, names in enumerate(entries)
    ]
