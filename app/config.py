"""
Application configuration.

Loads settings from environment variables / .env file using pydantic-settings.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Application ──────────────────────────────────────────
    APP_NAME: str = "Inventory Management & Stock Alert System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # ── Database ─────────────────────────────────────────────
    DATABASE_URL: str = "sqlite+aiosqlite:///./inventory.db"

    # ── Security / JWT ───────────────────────────────────────
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"

    # ── SMTP Email ───────────────────────────────────────────
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    SMTP_TLS: bool = True

    # ── Slack ────────────────────────────────────────────────
    SLACK_WEBHOOK_URL: str = ""
    SLACK_CHANNEL: str = "#inventory-alerts"

    # ── Alert Thresholds ─────────────────────────────────────
    DEFAULT_LOW_STOCK_THRESHOLD: int = 10
    CRITICAL_STOCK_THRESHOLD: int = 3
    ALERT_CHECK_INTERVAL_MINUTES: int = 30

    # ── Reports ──────────────────────────────────────────────
    REPORT_OUTPUT_DIR: str = "./reports"
    RESTOCK_REPORT_SCHEDULE_CRON: str = "0 8 * * 1"  # Every Monday 8 AM

    @property
    def report_path(self) -> Path:
        path = Path(self.REPORT_OUTPUT_DIR)
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
