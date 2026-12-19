from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.db.session import check_database_connection

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
def read_root() -> dict[str, str]:
    """Basic API welcome response for Phase 1 setup verification."""
    return {
        "application": settings.app_name,
        "status": "running",
        "phase": "1 - project foundation",
    }


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Report API status and whether PostgreSQL is currently reachable."""
    db_ok = check_database_connection()
    return {
        "status": "ok",
        "environment": settings.app_env,
        "database": "connected" if db_ok else "unreachable",
    }
