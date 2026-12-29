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
    import os
    from pathlib import Path as _P

    # Resolve alembic.ini from ALembic config env var, the package root,
    # or the current working directory — whichever is first found.
    candidates = [
        os.environ.get("ALEMBIC_CONFIG"),
        str(_P(__file__).resolve().parents[3] / "alembic.ini"),  # repo root
        "alembic.ini",
    ]
    cfg_path = next((c for c in candidates if c and _P(c).is_file()), None)
    if cfg_path is None:
        raise RuntimeError(
            "alembic.ini not found — mount it into the container or set ALEMBIC_CONFIG"
        )
    cfg = Config(cfg_path)
    # env.py injects the URL from Settings; no need to set it here
    with engine.connect() as conn:
        tables = set(inspect(conn).get_table_names())
    if "alembic_version" not in tables:
        log.info("schema_initial_migration")
    else:
        log.info("schema_ensure_at_head")
    command.upgrade(cfg, "head")
