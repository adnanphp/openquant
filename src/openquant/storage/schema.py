"""Schema management helpers.

In Phase 1, Alembic owns the schema. `ensure_schema()` verifies the DB is at
the expected head revision; it never uses metadata.create_all.
"""
from __future__ import annotations

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from sqlalchemy.engine import Engine

from openquant.shared.logging import get_logger

log = get_logger(__name__)


def ensure_schema(engine: Engine) -> None:
    """Run alembic upgrade head. Idempotent — no-op if already at head."""
    cfg = Config("alembic.ini")
    # env.py injects the URL from Settings; no need to set it here
    with engine.connect() as conn:
        tables = set(inspect(conn).get_table_names())
    if "alembic_version" not in tables:
        log.info("schema_initial_migration")
    else:
        log.info("schema_ensure_at_head")
    command.upgrade(cfg, "head")
