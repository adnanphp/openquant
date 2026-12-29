"""OpenSearch index: full-text + kNN vector over news articles."""

from __future__ import annotations

from opensearchpy import OpenSearch, helpers

from openquant.nlp.config import NLPConfig
from openquant.shared.logging import get_logger

log = get_logger(__name__)

INDEX_BODY = {
    "settings": {
        "index": {
            "knn": True,
            "knn.space_type": "cosinesimil",
            "number_of_shards": 1,
            "number_of_replicas": 0,
        }
    },
    "mappings": {
        "properties": {
            "external_id": {"type": "keyword"},
            "symbol": {"type": "keyword"},
            "published_at": {"type": "date"},
            "source": {"type": "keyword"},
            "title": {"type": "text", "analyzer": "standard"},
            "summary": {"type": "text"},
            "url": {"type": "keyword"},
            "embedding": {
                "type": "knn_vector",
                "dimension": NLPConfig().embedding_dim,
            },
        }
    },
}


def get_client(cfg: NLPConfig | None = None) -> OpenSearch:
    cfg = cfg or NLPConfig()
    return OpenSearch(
        hosts=[{"host": cfg.opensearch_host, "port": cfg.opensearch_port}],
        use_ssl=False,
        verify_certs=False,
    )


def ensure_index(client: OpenSearch, cfg: NLPConfig | None = None) -> None:
    cfg = cfg or NLPConfig()
    if client.indices.exists(index=cfg.opensearch_index):
        log.info("index_exists", index=cfg.opensearch_index)
        return
    client.indices.create(index=cfg.opensearch_index, body=INDEX_BODY)
    log.info("index_created", index=cfg.opensearch_index)


def bulk_index(client: OpenSearch, docs: list[dict], cfg: NLPConfig | None = None) -> int:
    """Index news docs with embeddings. Idempotent via external_id."""
    cfg = cfg or NLPConfig()
    if not docs:
        return 0

    def _actions():
        for d in docs:
            yield {
                "_op_type": "index",
                "_index": cfg.opensearch_index,
                "_id": d["external_id"],
                "_source": d,
            }

    helpers.bulk(client, _actions(), chunk_size=200, request_timeout=60)
    client.indices.refresh(index=cfg.opensearch_index)
    log.info("bulk_indexed", count=len(docs), index=cfg.opensearch_index)
    return len(docs)
