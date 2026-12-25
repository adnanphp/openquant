"""PostgreSQL storage for Phase 1 raw tables."""
from __future__ import annotations

from datetime import UTC, date, datetime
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
from sqlalchemy.dialects.postgresql import JSONB, insert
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
    """Build a SQLAlchemy engine.

    SQLAlchemy 2.x supports the native psycopg3 dialect
    (`postgresql+psycopg://`). SQLAlchemy 1.4 (shipped with Airflow 2.9.x)
    only understands `postgresql+psycopg2://`. Detect the version and pick
    the matching driver so the same code works in both environments.
    """
    import sqlalchemy as _sa

    s = get_settings()
    if _sa.__version__.startswith("1."):
        driver = "postgresql+psycopg2"
    else:
        driver = "postgresql+psycopg"
    url = (
        f"{driver}://{s.postgres_user}:{s.postgres_password}"
        f"@{s.postgres_host}:{s.postgres_port}/{s.postgres_db}"
    )
    return create_engine(url, pool_pre_ping=True)


def ensure_tables(engine: Engine) -> None:
    """DEPRECATED: use openquant.storage.schema.ensure_schema instead.

    Kept for ad-hoc test setup only. Production paths go through Alembic.
    """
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


# --- Phase 1 additions: news, fundamentals, economic ---

raw_news = Table(
    "raw_news",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("external_id", String(128), nullable=False),
    Column("symbol", String(16)),
    Column("published_at", DateTime(timezone=True), nullable=False),
    Column("source", String(64), nullable=False),
    Column("title", Text, nullable=False),
    Column("url", Text),
    Column("summary", Text),
    Column("raw_payload", JSONB),  # native JSON; was Text, broke on nested Finnhub payloads
    Column("ingested_at", DateTime(timezone=True), nullable=False),
    UniqueConstraint("source", "external_id", name="uq_raw_news"),
)

raw_fundamentals = Table(
    "raw_fundamentals",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("symbol", String(16), nullable=False),
    Column("snapshot_date", Date, nullable=False),
    Column("market_cap", Numeric(24, 2)),
    Column("trailing_pe", Numeric(18, 6)),
    Column("forward_pe", Numeric(18, 6)),
    Column("trailing_eps", Numeric(18, 6)),
    Column("forward_eps", Numeric(18, 6)),
    Column("price_to_book", Numeric(18, 6)),
    Column("price_to_sales", Numeric(18, 6)),
    Column("profit_margin", Numeric(18, 6)),
    Column("operating_margin", Numeric(18, 6)),
    Column("gross_margin", Numeric(18, 6)),
    Column("return_on_equity", Numeric(18, 6)),
    Column("return_on_assets", Numeric(18, 6)),
    Column("debt_to_equity", Numeric(18, 6)),
    Column("total_revenue", Numeric(24, 2)),
    Column("revenue_growth", Numeric(18, 6)),
    Column("ebitda", Numeric(24, 2)),
    Column("total_debt", Numeric(24, 2)),
    Column("total_cash", Numeric(24, 2)),
    Column("free_cashflow", Numeric(24, 2)),
    Column("sector", String(64)),
    Column("industry", String(128)),
    Column("source", String(32), nullable=False, server_default="yfinance"),
    Column("ingested_at", DateTime(timezone=True), nullable=False),
    UniqueConstraint("symbol", "snapshot_date", name="uq_raw_fundamentals"),
)

raw_economic = Table(
    "raw_economic",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("series_id", String(32), nullable=False),
    Column("observation_date", Date, nullable=False),
    Column("value", Numeric(18, 6)),
    Column("source", String(16), nullable=False, server_default="fred"),
    Column("ingested_at", DateTime(timezone=True), nullable=False),
    UniqueConstraint("series_id", "observation_date", name="uq_raw_economic"),
)


def upsert_news(engine: Engine, rows: list[dict[str, Any]]) -> int:
    if not rows:
        return 0
    import json as _json

    now = datetime.now(UTC)

    def _coerce(v: Any) -> Any:
        """SQLAlchemy JSONB wants plain JSON-able values."""
        return _json.loads(_json.dumps(v, default=str))

    payload = [
        {
            "external_id": r["external_id"],
            "symbol": r.get("symbol"),
            "published_at": r["published_at"],
            "source": r["source"],
            "title": r["title"],
            "url": r.get("url"),
            "summary": r.get("summary"),
            "raw_payload": _coerce(r.get("raw_payload", {})),
            "ingested_at": now,
        }
        for r in rows
    ]
    stmt = insert(raw_news).values(payload)
    stmt = stmt.on_conflict_do_update(
        index_elements=["source", "external_id"],
        set_={"title": stmt.excluded.title, "ingested_at": stmt.excluded.ingested_at},
    )
    with engine.begin() as conn:
        conn.execute(stmt)
    return len(payload)


def upsert_fundamentals(engine: Engine, rows: list[dict[str, Any]]) -> int:
    if not rows:
        return 0
    now = datetime.now(UTC)
    payload = [{**r, "ingested_at": now} for r in rows]
    stmt = insert(raw_fundamentals).values(payload)
    stmt = stmt.on_conflict_do_update(
        index_elements=["symbol", "snapshot_date"],
        set_={"ingested_at": stmt.excluded.ingested_at},
    )
    with engine.begin() as conn:
        conn.execute(stmt)
    return len(payload)


def upsert_economic(engine: Engine, rows: list[dict[str, Any]]) -> int:
    if not rows:
        return 0
    now = datetime.now(UTC)
    payload = [{**r, "ingested_at": now} for r in rows]
    stmt = insert(raw_economic).values(payload)
    stmt = stmt.on_conflict_do_update(
        index_elements=["series_id", "observation_date"],
        set_={"value": stmt.excluded.value, "ingested_at": stmt.excluded.ingested_at},
    )
    with engine.begin() as conn:
        conn.execute(stmt)
    return len(payload)


# --- Incremental ingestion helpers ---

def max_trade_date(engine: Engine, symbol: str) -> date | None:
    """Latest trade_date stored for a symbol, or None."""
    from sqlalchemy import func, select

    with engine.connect() as conn:
        result = conn.execute(
            select(func.max(raw_prices.c.trade_date)).where(
                raw_prices.c.symbol == symbol
            )
        ).scalar_one_or_none()
    return result


def max_news_published_at(engine: Engine, source: str, symbol: str | None) -> datetime | None:
    """Latest published_at stored for a (source, symbol)."""
    from sqlalchemy import func, select

    stmt = select(func.max(raw_news.c.published_at)).where(
        raw_news.c.source == source
    )
    if symbol is not None:
        stmt = stmt.where(raw_news.c.symbol == symbol)
    with engine.connect() as conn:
        result = conn.execute(stmt).scalar_one_or_none()
    return result


def max_economic_date(engine: Engine, series_id: str) -> date | None:
    """Latest observation_date for a FRED series."""
    from sqlalchemy import func, select

    with engine.connect() as conn:
        result = conn.execute(
            select(func.max(raw_economic.c.observation_date)).where(
                raw_economic.c.series_id == series_id
            )
        ).scalar_one_or_none()
    return result


def has_fundamental_today(engine: Engine, symbol: str, snapshot_date: date) -> bool:
    """True if a fundamentals snapshot already exists for symbol + date."""
    from sqlalchemy import select

    with engine.connect() as conn:
        row = conn.execute(
            select(raw_fundamentals.c.id).where(
                raw_fundamentals.c.symbol == symbol,
                raw_fundamentals.c.snapshot_date == snapshot_date,
            )
        ).first()
    return row is not None
