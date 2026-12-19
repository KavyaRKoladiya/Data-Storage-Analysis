from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base_class import Base


class FinancialSummary(Base):
    """Pre-aggregated daily/monthly/yearly totals refreshed by Airflow in Phase 5."""

    __tablename__ = "financial_summaries"
    __table_args__ = (
        CheckConstraint(
            "granularity IN ('daily', 'monthly', 'yearly')",
            name="ck_financial_summaries_granularity",
        ),
        UniqueConstraint(
            "period_start",
            "granularity",
            name="uq_financial_summaries_period_granularity",
        ),
        Index(
            "ix_financial_summaries_granularity_period",
            "granularity",
            "period_start",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    granularity: Mapped[str] = mapped_column(String(20), nullable=False)
    total_deposits: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )
    total_withdrawals: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )
    net_cashflow: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )
    transaction_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    refreshed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
