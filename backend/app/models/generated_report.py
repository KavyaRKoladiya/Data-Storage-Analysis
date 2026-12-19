from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

JsonType = JSON().with_variant(JSONB(), "postgresql")


class GeneratedReport(Base):
    """Metadata for exported CSV and Excel (.xlsx) financial reports."""

    __tablename__ = "generated_reports"
    __table_args__ = (
        CheckConstraint(
            "file_format IN ('csv', 'xlsx')",
            name="ck_generated_reports_file_format",
        ),
        Index("ix_generated_reports_generated_by", "generated_by"),
        Index("ix_generated_reports_created_at", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    report_name: Mapped[str] = mapped_column(String(200), nullable=False)
    file_format: Mapped[str] = mapped_column(String(10), nullable=False)
    filters_json: Mapped[dict[str, Any]] = mapped_column(JsonType, nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    generated_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    # Relationships
    generator = relationship("User", back_populates="reports")
