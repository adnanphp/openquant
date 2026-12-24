"""Consume market-prices from Kafka, write to Postgres streaming_prices."""
from __future__ import annotations

import json
from datetime import datetime, UTC

from kafka import KafkaConsumer
from sqlalchemy import (
    BigInteger,
    Column,
    Date,
    DateTime,
    MetaData,
    Numeric,
    String,
    Table,
    UniqueConstraint,
    create_engine,
)
from sqlalchemy.dialects.postgresql import insert

from openquant.shared.config import get_settings
from openquant.shared.logging import get_logger

log = get_logger(__name__)

TOPIC = "market-prices"
BOOTSTRAP = "localhost:9092"
GROUP_ID = "openquant-streaming-consumer"

metadata = MetaData()

streaming_prices = Table(
    "streaming_prices",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("symbol", String(16), nullable=False),
    Column("trade_date", Date, nullable=False),
    Column("close", Numeric(18, 6)),
    Column("volume", BigInteger),
    Column("kafka_offset", BigInteger),
    Column("consumed_at", DateTime(timezone=True), nullable=False),
    UniqueConstraint("symbol", "trade_date", name="uq_streaming_prices"),
)


def _engine():
    s = get_settings()
    url = (
        f"postgresql+psycopg://{s.postgres_user}:{s.postgres_password}"
        f"@{s.postgres_host}:{s.postgres_port}/{s.postgres_db}"
    )
    return create_engine(url)


def run_consumer(max_messages: int | None = None) -> int:
    engine = _engine()
    metadata.create_all(engine)

    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=BOOTSTRAP,
        group_id=GROUP_ID,
        auto_offset_reset="earliest",
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        consumer_timeout_ms=10000,
    )

    count = 0
    try:
        for msg in consumer:
            payload = msg.value
            now = datetime.now(UTC)
            stmt = insert(streaming_prices).values(
                symbol=payload["symbol"],
                trade_date=payload["trade_date"],
                close=payload.get("close"),
                volume=payload.get("volume"),
                kafka_offset=msg.offset,
                consumed_at=now,
            )
            stmt = stmt.on_conflict_do_nothing(
                index_elements=["symbol", "trade_date"]
            )
            with engine.begin() as conn:
                conn.execute(stmt)
            count += 1
            if max_messages and count >= max_messages:
                break
        log.info("consumed", topic=TOPIC, messages=count)
    finally:
        consumer.close()
    return count


if __name__ == "__main__":
    import sys

    n = int(sys.argv[1]) if len(sys.argv) > 1 else None
    print(f"consumed {run_consumer(max_messages=n)} messages")
