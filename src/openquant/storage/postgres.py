"""PostgreSQL storage for Phase 1 raw tables."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    Column,
    Date,
    DateTime,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    UniqueConstraint,
    create_engine,
)
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Engine

from openquant.shared.config import get_settings
from openquant.shared.logging import get_logger

log = get_logger(__name__)

metadata = MetaData()

raw_prices = Table(
    "raw_prices",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("symbol", String(16), nullable=False),
    Column("trade_date", Date, nullable=False),
    Column("open", Numeric(18, 6)),
    Column("high", Numeric(18, 6)),
    Column("low", Numeric(18, 6)),
    Column("close", Numeric(18, 6)),
    Column("adj_close", Numeric(18, 6)),
    Column("volume", BigInteger),
    Column("source", String(32), nullable=False, server_default="yfinance"),
    Column("ingested_at", DateTime(timezone=True), nullable=False),
    UniqueConstraint("symbol", "trade_date", name="uq_raw_prices"),
)

raw_corporate_actions = Table(
    "raw_corporate_actions",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("symbol", String(16), nullable=False),
    Column("action_date", Date, nullable=False),
    Column("action_type", String(16), nullable=False),
    Column("value", Numeric(18, 6), nullable=False),
    Column("source", String(32), nullable=False, server_default="yfinance"),
    Column("ingested_at", DateTime(timezone=True), nullable=False),
    UniqueConstraint(
        "symbol", "action_date", "action_type", name="uq_corp_action"
    ),
)

ingestion_runs = Table(
    "ingestion_runs",
    metadata,
    Column("run_id", BigInteger, primary_key=True, autoincrement=True),
    Column("connector", String(64), nullable=False),
    Column("started_at", DateTime(timezone=True), nullable=False),
    Column("finished_at", DateTime(timezone=True)),
    Column("status", String(16), nullable=False, server_default="running"),
    Column("rows_ingested", BigInteger, server_default="0"),
    Column("error_message", Text),
)


def get_engine() -> Engine:
    s = get_settings()
    url = (
        f"postgresql+psycopg://{s.postgres_user}:{s.postgres_password}"
        f"@{s.postgres_host}:{s.postgres_port}/{s.postgres_db}"
    )
    return create_engine(url, pool_pre_ping=True)


def ensure_tables(engine: Engine) -> None:
    metadata.create_all(engine)


def upsert_prices(engine: Engine, rows: list[dict[str, Any]]) -> int:
    """Idempotent upsert on (symbol, trade_date)."""
    if not rows:
        return 0
    now = datetime.now(UTC)
    payload = [
        {
            "symbol": r["symbol"],
            "trade_date": r["trade_date"],
            "open": r.get("open"),
            "high": r.get("high"),
            "low": r.get("low"),
            "close": r.get("close"),
            "adj_close": r.get("adj_close"),
            "volume": r.get("volume"),
            "source": r.get("source", "yfinance"),
            "ingested_at": now,
        }
        for r in rows
    ]
    stmt = insert(raw_prices).values(payload)
    stmt = stmt.on_conflict_do_update(
        index_elements=["symbol", "trade_date"],
        set_={
            "open": stmt.excluded.open,
            "high": stmt.excluded.high,
            "low": stmt.excluded.low,
            "close": stmt.excluded.close,
            "adj_close": stmt.excluded.adj_close,
            "volume": stmt.excluded.volume,
            "ingested_at": stmt.excluded.ingested_at,
        },
    )
    with engine.begin() as conn:
        conn.execute(stmt)
    return len(payload)


def upsert_corporate_actions(engine: Engine, rows: list[dict[str, Any]]) -> int:
    if not rows:
        return 0
    now = datetime.now(UTC)
    payload = [
        {
            "symbol": r["symbol"],
            "action_date": r["action_date"],
            "action_type": r["action_type"],
            "value": r["value"],
            "source": r.get("source", "yfinance"),
            "ingested_at": now,
        }
        for r in rows
    ]
    stmt = insert(raw_corporate_actions).values(payload)
    stmt = stmt.on_conflict_do_update(
        index_elements=["symbol", "action_date", "action_type"],
        set_={"value": stmt.excluded.value, "ingested_at": stmt.excluded.ingested_at},
    )
    with engine.begin() as conn:
        conn.execute(stmt)
    return len(payload)


def record_run_start(engine: Engine, connector: str) -> int:
    with engine.begin() as conn:
        result = conn.execute(
            ingestion_runs.insert().values(
                connector=connector,
                started_at=datetime.now(UTC),
                status="running",
                rows_ingested=0,
            )
        )
        pk = result.inserted_primary_key
        if pk is None:
            raise RuntimeError("insert into ingestion_runs returned no primary key")
        return int(pk[0])


def record_run_finish(
    engine: Engine, run_id: int, *, rows: int, error: str | None = None
) -> None:
    with engine.begin() as conn:
        conn.execute(
            ingestion_runs.update()
            .where(ingestion_runs.c.run_id == run_id)
            .values(
                finished_at=datetime.now(UTC),
                status="failed" if error else "success",
                rows_ingested=rows,
                error_message=error,
            )
        )
