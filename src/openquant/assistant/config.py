"""Assistant configuration."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class AssistantSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "/opt/airflow/.env"),
        extra="ignore",
        case_sensitive=False,
    )

    # pgvector Postgres
    pgvector_host: str = "localhost"
    pgvector_port: int = 5433
    pgvector_user: str = "openquant"
    pgvector_password: str = "change-me"
    pgvector_db: str = "openquant_rag"

    # LLM (Groq — no local image needed)
    groq_model: str = "llama-3.3-70b-versatile"

    # Embeddings — same model as Phase 5
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384

    # Retrieval
    top_k: int = 5
    chunk_size: int = 500
    chunk_overlap: int = 50

    # Platform API (for tool calls)
    api_base_url: str = "http://localhost:8000"


def get_assistant_settings() -> AssistantSettings:
    return AssistantSettings()
