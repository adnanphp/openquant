"""NLP model configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NLPConfig:
    finbert_model: str = "ProsusAI/finbert"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384
    spacy_model: str = "en_core_web_md"
    opensearch_index: str = "openquant_news"
    opensearch_host: str = "localhost"
    opensearch_port: int = 9200
    max_text_length: int = 512
