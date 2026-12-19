from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

JsonType = JSON().with_variant(JSONB(), "postgresql")


class DatasetUpload(Base):
    """Tracks uploaded CSV/Excel batches, ETL progress, heartbeat, and errors."""

    __tablename__ = "dataset_uploads"
    __table_args__ = (
        CheckConstraint(
            "file_type IN ('csv', 'xlsx')",
            name="ck_dataset_uploads_file_type",
        ),
        CheckConstraint(
            "status IN ('pending', 'processing', 'completed', 'partial', 'failed')",
            name="ck_dataset_uploads_status",
        ),
        CheckConstraint(
            "attempt_count >= 0",
            name="ck_dataset_uploads_attempt_count",
        ),
        Index("ix_dataset_uploads_status", "status"),
        Index("ix_dataset_uploads_created_at", "created_at"),
        Index("ix_dataset_uploads_status_heartbeat", "status", "heartbeat_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(10), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending",
        server_default=text("'pending'"),
    )
    total_rows: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    valid_rows: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    failed_rows: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    error_summary: Mapped[dict[str, Any] | None] = mapped_column(JsonType, nullable=True)
    airflow_run_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    processing_token: Mapped[str | None] = mapped_column(String(64), nullable=True)
    attempt_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    heartbeat_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    uploaded_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    uploader = relationship("User", back_populates="uploads")
    transactions = relationship("Transaction", back_populates="upload")
