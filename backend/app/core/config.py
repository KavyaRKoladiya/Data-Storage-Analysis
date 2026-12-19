from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables or backend/.env."""

    app_name: str = "Data Storage Analysis API"
    app_env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173"

    # Database
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/data_storage_analysis"

    # Security / JWT (Phase 2 uses JWT values)
    jwt_secret_key: str = ""
    access_token_expire_minutes: int = 30

    # Initial Admin seed (never hardcode passwords)
    initial_admin_name: str = ""
    initial_admin_email: str = ""
    initial_admin_password: str = ""

    # Upload / ETL configuration (Phase 3 & Phase 5)
    etl_mode: str = "direct"
    max_upload_size_mb: int = 10
    upload_stale_timeout_minutes: int = 15
    max_upload_attempts: int = 3

    # Redis (Phase 5)
    redis_url: str = "redis://localhost:6379/0"

    # Data directories
    data_dir: Path = PROJECT_ROOT / "data"

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Split comma-separated CORS origins into a clean list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance so .env is parsed once per process."""
    return Settings()
