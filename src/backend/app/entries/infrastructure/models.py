"""Tables of the entries module."""

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import CHAR, CheckConstraint, Date, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.db import Base
from app.shared.infrastructure.types import UtcDateTime


class EntryRow(Base):
    __tablename__ = "entries"
    __table_args__ = (
        CheckConstraint("kind IN ('income', 'expense')", name="kind"),
        CheckConstraint("amount > 0", name="amount_positive"),  # RB-01
        CheckConstraint("currency IN ('BRL', 'USD', 'EUR')", name="currency"),  # RB-02
        # List order and keyset cursor (RF-05.5, RF-06.5).
        Index("ix_entries_workspace_date_id", "workspace_id", "date", "id"),
        # Linked records of a category (RF-04.2, RF-04.3).
        Index("ix_entries_workspace_category", "workspace_id", "category_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"))
    kind: Mapped[str] = mapped_column(String(16))
    # RESTRICT: a category with entries cannot disappear (RF-04.2).
    category_id: Mapped[UUID] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"))
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))  # RNF-02
    currency: Mapped[str] = mapped_column(CHAR(3))
    date: Mapped[date] = mapped_column(Date)
    description: Mapped[str | None] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime)
