"""Replay Silver prices from MinIO into Kafka topic market-prices."""
from __future__ import annotations

import io
import json
from datetime import date

import polars as pl
from kafka import KafkaProducer

from openquant.shared.logging import get_logger
from openquant.storage.minio_client import SILVER, get_minio_client

log = get_logger(__name__)

TOPIC = "market-prices"
BOOTSTRAP = "localhost:9092"


def _get_producer() -> KafkaProducer:
    return KafkaProducer(
        bootstrap_servers=BOOTSTRAP,
        value_serializer=lambda v: json.dumps(v, default=str).encode("utf-8"),
        acks="all",
        retries=3,
    )


def _read_silver_prices() -> pl.DataFrame:
    client = get_minio_client()
    resp = client.get_object(SILVER, "prices/prices.parquet")
    try:
        return pl.read_parquet(io.BytesIO(resp.read()))
    finally:
        resp.close()
        resp.release_conn()


def produce_prices(limit: int | None = None) -> int:
    """Send price bars to Kafka. Each message is one symbol+date bar."""
    df = _read_silver_prices()
    if limit:
        df = df.head(limit)

    producer = _get_producer()
    sent = 0
    try:
        for row in df.iter_rows(named=True):
            producer.send(TOPIC, value=row)
            sent += 1
        producer.flush()
        log.info("produced", topic=TOPIC, messages=sent)
    finally:
        producer.close()
    return sent


if __name__ == "__main__":
    import sys

    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    print(f"produced {produce_prices(limit=n)} messages")
