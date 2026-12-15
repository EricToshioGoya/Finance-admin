"""users theme

Revision ID: 32b679e55a2c
Revises: 7c3e1a52b9d4
Create Date: 2026-12-15 13:20:44

Saved theme of RF-19.2. Nullable with no backfill: existing users keep following the operating
system (RF-19.3) until they toggle the theme (plan S11/S12).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "32b679e55a2c"
down_revision: str | None = "7c3e1a52b9d4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("theme", sa.String(length=5), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "theme")
