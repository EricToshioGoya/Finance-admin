"""categories icon and color

Revision ID: 7c3e1a52b9d4
Revises: 2449a6105c6a
Create Date: 2026-12-11 17:00:00

Adds the appearance of RF-02.7. Existing default categories (Appendix A, either language) get
their Appendix B appearance; any other row gets tag/slate (plan S2, data model changes).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "7c3e1a52b9d4"
down_revision: str | None = "2449a6105c6a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Snapshot of Appendices A and B at the time of this migration (kind, name, icon, color).
DEFAULT_APPEARANCE: list[tuple[str, str, str, str]] = [
    ("income_source", "Salary", "wallet", "green"),
    ("income_source", "Salário", "wallet", "green"),
    ("income_source", "Rental income", "home", "teal"),
    ("income_source", "Aluguel", "home", "teal"),
    ("income_source", "Dividends", "coins", "cyan"),
    ("income_source", "Dividendos", "coins", "cyan"),
    ("income_source", "Other income", "more-horizontal", "slate"),
    ("income_source", "Outras receitas", "more-horizontal", "slate"),
    ("expense_category", "Income tax", "landmark", "red"),
    ("expense_category", "Imposto de renda", "landmark", "red"),
    ("expense_category", "Housing", "home", "orange"),
    ("expense_category", "Moradia", "home", "orange"),
    ("expense_category", "Food", "utensils", "amber"),
    ("expense_category", "Alimentação", "utensils", "amber"),
    ("expense_category", "Transportation", "car", "blue"),
    ("expense_category", "Transporte", "car", "blue"),
    ("expense_category", "Health", "heart-pulse", "pink"),
    ("expense_category", "Saúde", "heart-pulse", "pink"),
    ("expense_category", "Education", "graduation-cap", "indigo"),
    ("expense_category", "Educação", "graduation-cap", "indigo"),
    ("expense_category", "Leisure", "gamepad", "violet"),
    ("expense_category", "Lazer", "gamepad", "violet"),
    ("expense_category", "Interest", "percent", "brown"),
    ("expense_category", "Juros", "percent", "brown"),
    ("expense_category", "Other expenses", "more-horizontal", "slate"),
    ("expense_category", "Outras despesas", "more-horizontal", "slate"),
    ("investment_type", "Fixed income (CDB)", "piggy-bank", "green"),
    ("investment_type", "Renda fixa (CDB)", "piggy-bank", "green"),
    ("investment_type", "Treasury bonds", "landmark", "blue"),
    ("investment_type", "Tesouro Direto", "landmark", "blue"),
    ("investment_type", "Stocks", "trending-up", "indigo"),
    ("investment_type", "Ações", "trending-up", "indigo"),
    ("investment_type", "REITs", "building", "teal"),
    ("investment_type", "FIIs", "building", "teal"),
    ("investment_type", "Funds", "chart-pie", "violet"),
    ("investment_type", "Fundos", "chart-pie", "violet"),
    ("investment_type", "Crypto", "bitcoin", "amber"),
    ("investment_type", "Cripto", "bitcoin", "amber"),
    ("investment_type", "Other investments", "more-horizontal", "slate"),
    ("investment_type", "Outros investimentos", "more-horizontal", "slate"),
    ("liability_type", "Mortgage", "home", "red"),
    ("liability_type", "Financiamento imobiliário", "home", "red"),
    ("liability_type", "Vehicle financing", "car", "orange"),
    ("liability_type", "Financiamento de veículo", "car", "orange"),
    ("liability_type", "Personal loan", "credit-card", "pink"),
    ("liability_type", "Empréstimo pessoal", "credit-card", "pink"),
    ("liability_type", "Other liabilities", "more-horizontal", "slate"),
    ("liability_type", "Outras dívidas", "more-horizontal", "slate"),
]


def upgrade() -> None:
    op.add_column(
        "categories",
        sa.Column("icon", sa.String(length=32), nullable=False, server_default="tag"),
    )
    op.add_column(
        "categories",
        sa.Column("color", sa.String(length=16), nullable=False, server_default="slate"),
    )
    update = sa.text(
        "UPDATE categories SET icon = :icon, color = :color WHERE kind = :kind AND name = :name"
    )
    for kind, name, icon, color in DEFAULT_APPEARANCE:
        op.execute(update.bindparams(kind=kind, name=name, icon=icon, color=color))
    # New rows always receive icon and color from the application.
    op.alter_column("categories", "icon", server_default=None)
    op.alter_column("categories", "color", server_default=None)


def downgrade() -> None:
    op.drop_column("categories", "color")
    op.drop_column("categories", "icon")
