"""API configuration."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class APISettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "/opt/airflow/.env"),
        extra="ignore",
        case_sensitive=False,
    )

    jwt_secret: str = "change-me-jwt-secret-32-chars-minimum"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    redis_url: str = "redis://localhost:6379/0"
    cache_ttl_seconds: int = 300


def get_api_settings() -> APISettings:
    return APISettings()
