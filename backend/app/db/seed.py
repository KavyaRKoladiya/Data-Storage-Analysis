"""Idempotent initial Administrator seed script.

Usage (from backend/ directory):
    python -m app.db.seed

Required environment variables (in backend/.env or shell):
    INITIAL_ADMIN_NAME
    INITIAL_ADMIN_EMAIL
    INITIAL_ADMIN_PASSWORD
"""

import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User


def seed_initial_admin(
    db: Session,
    full_name: str,
    email: str,
    password: str,
) -> tuple[bool, str]:
    """Create the initial Administrator account if it does not already exist.

    Returns (created, message). Never overwrites an existing user.
    """
    clean_name = full_name.strip()
    clean_email = email.strip().lower()

    if not clean_name or not clean_email or not password:
        raise ValueError(
            "INITIAL_ADMIN_NAME, INITIAL_ADMIN_EMAIL, and INITIAL_ADMIN_PASSWORD "
            "must all be set and non-empty."
        )

    existing_user = db.execute(
        select(User).where(User.email == clean_email)
    ).scalar_one_or_none()

    if existing_user is not None:
        return False, f"User '{clean_email}' already exists (role={existing_user.role}). Skipping."

    admin_user = User(
        full_name=clean_name,
        email=clean_email,
        password_hash=hash_password(password),
        role="admin",
        is_active=True,
    )
    db.add(admin_user)
    db.commit()
    return True, f"Created initial Administrator account for '{clean_email}'."


def main() -> int:
    settings = get_settings()
    try:
        with SessionLocal() as db:
            _, message = seed_initial_admin(
                db=db,
                full_name=settings.initial_admin_name,
                email=settings.initial_admin_email,
                password=settings.initial_admin_password,
            )
            print(message)
            return 0
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
