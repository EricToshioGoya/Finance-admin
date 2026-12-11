"""Application settings read from environment variables (constitution rule 6)."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated at startup; a missing or invalid variable stops the API."""

    model_config = SettingsConfigDict(env_prefix="FA_", env_file=".env", extra="ignore")

    environment: str = Field(default="development", pattern="^(development|test|production)$")
    database_url: PostgresDsn
    # Folder with the built web app (single origin, ADR-0009); unset in development.
    frontend_dist: Path | None = None
    # Bearer token for /api/internal/jobs/* called by the scheduled workflow.
    jobs_token: SecretStr
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_sender: str = "no-reply@finance-admin.local"
    smtp_starttls: bool = False
    smtp_username: str | None = None
    smtp_password: SecretStr | None = None
    # Public address of the web app, used in password reset links.
    public_url: str = "http://localhost:5173"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()  # values come from the environment
