from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class Transaction(Base):
    """Deposit or withdrawal record with non-destructive voiding support."""

    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint(
            "transaction_type IN ('deposit', 'withdrawal')",
            name="ck_transactions_transaction_type",
        ),
        CheckConstraint(
            "amount > 0",
            name="ck_transactions_amount_positive",
        ),
        CheckConstraint(
            "(is_voided = false AND voided_at IS NULL AND void_reason IS NULL) "
            "OR (is_voided = true AND voided_at IS NOT NULL AND void_reason IS NOT NULL)",
            name="ck_transactions_void_consistency",
        ),
        Index("ix_transactions_account_id", "account_id"),
        Index("ix_transactions_transaction_date", "transaction_date"),
        Index("ix_transactions_transaction_type", "transaction_type"),
        Index("ix_transactions_category", "category"),
        Index("ix_transactions_upload_id", "upload_id"),
        Index("ix_transactions_date_type", "transaction_date", "transaction_type"),
        Index(
            "ix_transactions_active_date_type",
            "transaction_date",
            "transaction_type",
            postgresql_where=text("is_voided = false"),
            sqlite_where=text("is_voided = 0"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    transaction_ref: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id", ondelete="RESTRICT"),
        nullable=False,
    )
    upload_id: Mapped[int | None] = mapped_column(
        ForeignKey("dataset_uploads.id", ondelete="SET NULL"),
        nullable=True,
    )
    transaction_type: Mapped[str] = mapped_column(String(20), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    category: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
        default="uncategorized",
        server_default=text("'uncategorized'"),
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    transaction_date: Mapped[date] = mapped_column(Date, nullable=False)

    # Non-destructive void/cancel audit columns
    is_voided: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    voided_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    voided_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    void_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    account = relationship("Account", back_populates="transactions")
    upload = relationship("DatasetUpload", back_populates="transactions")
    creator = relationship(
        "User",
        foreign_keys=[created_by],
        back_populates="transactions_created",
    )
    voider = relationship(
        "User",
        foreign_keys=[voided_by],
        back_populates="transactions_voided",
    )
