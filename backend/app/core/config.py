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


def get_settings() -> Settings:
    """Return application settings."""
    return Settings()
