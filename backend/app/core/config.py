"""Application configuration via Pydantic BaseSettings (env and optional .env)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Load from environment and optional .env file."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/dbname"

    # JWT (required for auth)
    jwt_secret_key: str = "changethis"
    jwt_algorithm: str = "HS256"
    jwt_access_expires_seconds: int = 3600
    jwt_refresh_expires_days: int = 7
    jwt_issuer: str | None = None
    jwt_audience: str | None = None

    # Lockout (per FRD §5.0.6)
    lockout_failed_attempts: int = 5
    lockout_duration_minutes: int = 15


def get_settings() -> Settings:
    """Return application settings."""
    return Settings()
