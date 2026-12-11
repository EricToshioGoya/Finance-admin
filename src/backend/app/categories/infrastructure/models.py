"""Tables of the categories module."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.db import Base
from app.shared.infrastructure.types import UtcDateTime


class CategoryRow(Base):
    __tablename__ = "categories"
    __table_args__ = (
        # RB-04: names unique per kind in a workspace, case-insensitive, ignoring spaces.
        Index(
            "uq_categories_workspace_kind_name",
            "workspace_id",
            "kind",
            text("lower(trim(name))"),
            unique=True,
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="CASCADE"), index=True
    )
    kind: Mapped[str] = mapped_column(String(32))
    name: Mapped[str] = mapped_column(String(40))
    position: Mapped[int]
    archived: Mapped[bool]
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    icon: Mapped[str] = mapped_column(String(32))  # token of Appendix B (RF-02.7)
    color: Mapped[str] = mapped_column(String(16))  # token of Appendix B (RF-02.7)
