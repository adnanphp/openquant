"""Application settings via pydantic-settings.

Phase 0 only defines the shape; Phase 1 populates usage.
"""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="OPENQUANT_", extra="ignore"
    )

    env: str = "dev"
    log_level: str = "INFO"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
