"""Phase 1 foundation checks (no live PostgreSQL required)."""

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from app.core.security import hash_password, verify_password
from app.db.base import Base
from app.db.seed import seed_initial_admin

EXPECTED_TABLES = {
    "users",
    "customers",
    "accounts",
    "dataset_uploads",
    "transactions",
    "financial_summaries",
    "generated_reports",
    "audit_logs",
}


def test_metadata_contains_all_8_tables() -> None:
    assert set(Base.metadata.tables.keys()) == EXPECTED_TABLES


def test_password_hashing_and_verification() -> None:
    hashed = hash_password("StrongTestPass!123")
    assert hashed != "StrongTestPass!123"
    assert verify_password("StrongTestPass!123", hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_seed_initial_admin_is_idempotent() -> None:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, future=True)

    inspector = inspect(engine)
    assert set(inspector.get_table_names()) == EXPECTED_TABLES

    with TestingSession() as db:
        created_first, _ = seed_initial_admin(
            db,
            full_name="Test Admin",
            email="Admin@Example.com",
            password="SecurePassword#1",
        )
        created_second, _ = seed_initial_admin(
            db,
            full_name="Another Name",
            email="admin@example.com",
            password="DifferentPassword#2",
        )

    assert created_first is True
    assert created_second is False
