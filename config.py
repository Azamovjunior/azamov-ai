# ============================================================
# config.py — Central configuration loader
# Reads all settings from .env file using pydantic-settings
# ============================================================

from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List
import os


class Settings(BaseSettings):
    """
    All bot settings are loaded from the .env file.
    Pydantic validates types automatically.
    """

    # --- Telegram ---
    BOT_TOKEN: str
    ADMIN_IDS: str  # Raw string; parsed below
    REQUIRED_CHANNELS: str  # Raw string; parsed below

    # --- Groq AI ---
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama3-8b-8192"

    # --- Database ---
    DATABASE_PATH: str = "database/bot.db"

    # --- Logging ---
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    # ── Parsed helpers ────────────────────────────────────────

    @property
    def admin_ids(self) -> List[int]:
        """Return list of admin user IDs as integers."""
        return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip()]

    @property
    def required_channels(self) -> List[str]:
        """Return list of channel usernames/IDs."""
        return [x.strip() for x in self.REQUIRED_CHANNELS.split(",") if x.strip()]


# Singleton — import `settings` everywhere
settings = Settings()
