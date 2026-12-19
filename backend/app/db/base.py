"""Import Base and all ORM models so Alembic can detect every table."""

from app.db.base_class import Base
from app.models import (  # noqa: F401
    Account,
    AuditLog,
    Customer,
    DatasetUpload,
    FinancialSummary,
    GeneratedReport,
    Transaction,
    User,
)

__all__ = ["Base"]
