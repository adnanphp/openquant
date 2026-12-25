"""Alembic environment — reads DB URL from Settings (.env)."""
from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from openquant.shared.config import get_settings
from openquant.storage.postgres import metadata

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Inject DB URL from Settings (never hard-code in alembic.ini)
import sqlalchemy as _sa

_s = get_settings()
_driver = "postgresql+psycopg2" if _sa.__version__.startswith("1.") else "postgresql+psycopg"
config.set_main_option(
    "sqlalchemy.url",
    f"{_driver}://{_s.postgres_user}:{_s.postgres_password}"
    f"@{_s.postgres_host}:{_s.postgres_port}/{_s.postgres_db}",
)

target_metadata = metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
