"""Sentence embeddings for OpenSearch kNN."""

from __future__ import annotations

from sentence_transformers import SentenceTransformer

from openquant.nlp.config import NLPConfig
from openquant.shared.logging import get_logger

log = get_logger(__name__)


class NewsEmbedder:
    def __init__(self, cfg: NLPConfig | None = None) -> None:
        self.cfg = cfg or NLPConfig()
        log.info("loading_embedder", model=self.cfg.embedding_model)
        self.model = SentenceTransformer(self.cfg.embedding_model)

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts, normalize_embeddings=True).tolist()
