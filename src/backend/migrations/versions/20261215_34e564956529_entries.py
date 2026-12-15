"""entries

Revision ID: 34e564956529
Revises: 32b679e55a2c
Create Date: 2026-12-15 14:57:33

Income and expense entries of S3 (plan: .specify/plans/s3-entries.md, data model changes).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "34e564956529"
down_revision: str | None = "32b679e55a2c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "entries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("workspace_id", sa.Uuid(), nullable=False),
        sa.Column("kind", sa.String(length=16), nullable=False),
        sa.Column("category_id", sa.Uuid(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=18, scale=2), nullable=False),
        sa.Column("currency", sa.CHAR(length=3), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("description", sa.String(length=200), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("kind IN ('income', 'expense')", name=op.f("ck_entries_kind")),
        sa.CheckConstraint("amount > 0", name=op.f("ck_entries_amount_positive")),
        sa.CheckConstraint("currency IN ('BRL', 'USD', 'EUR')", name=op.f("ck_entries_currency")),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["categories.id"],
            name=op.f("fk_entries_category_id_categories"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["workspace_id"],
            ["workspaces.id"],
            name=op.f("fk_entries_workspace_id_workspaces"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_entries")),
    )
    op.create_index(
        "ix_entries_workspace_date_id", "entries", ["workspace_id", "date", "id"], unique=False
    )
    op.create_index(
        "ix_entries_workspace_category", "entries", ["workspace_id", "category_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_entries_workspace_category", table_name="entries")
    op.drop_index("ix_entries_workspace_date_id", table_name="entries")
    op.drop_table("entries")
