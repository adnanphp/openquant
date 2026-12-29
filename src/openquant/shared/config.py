"""Application settings via pydantic-settings.

Field names match the keys in .env (no prefix).
Phase 0 defined the shape; Phase 1 adds DB + storage settings.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "/opt/airflow/.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Runtime
    env: str = "dev"
    log_level: str = "INFO"

    # PostgreSQL
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "openquant"
    postgres_user: str = "openquant"
    postgres_password: str = "change-me"

    # Redis (used from Phase 2)
    redis_url: str = "redis://localhost:6379/0"

    # MinIO / S3 (used from Phase 2)
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket_bronze: str = "openquant-bronze"
    minio_bucket_silver: str = "openquant-silver"
    minio_bucket_gold: str = "openquant-gold"

    # External APIs (Phase 1+)
    alpha_vantage_api_key: str = ""
    finnhub_api_key: str = ""
    fred_api_key: str = ""

    # Ollama (Phase 11)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
