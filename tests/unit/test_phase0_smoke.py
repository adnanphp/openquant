"""Phase 0 smoke tests: package imports, protocols exist, config loads."""

from __future__ import annotations

import openquant
from openquant.shared.config import Settings, get_settings
from openquant.shared.errors import (
    ConfigError,
    IngestionError,
    ModelError,
    NotFoundError,
    OpenQuantError,
    StorageError,
)
from openquant.shared.logging import configure_logging, get_logger
from openquant.shared.protocols import (
    DataConnector,
    ModelPredictor,
    StorageWriter,
    Strategy,
)


def test_version() -> None:
    assert openquant.__version__ == "0.1.0"


def test_settings_defaults() -> None:
    s = Settings()
    assert s.env in {"dev", "test", "prod", "local-k8s"}
    assert isinstance(s.log_level, str)


def test_get_settings_is_cached() -> None:
    assert get_settings() is get_settings()


def test_protocols_are_runtime_checkable() -> None:
    assert hasattr(DataConnector, "_is_runtime_protocol")
    assert hasattr(StorageWriter, "_is_runtime_protocol")
    assert hasattr(ModelPredictor, "_is_runtime_protocol")
    assert hasattr(Strategy, "_is_runtime_protocol")


def test_error_hierarchy() -> None:
    for exc in (ConfigError, IngestionError, StorageError, ModelError, NotFoundError):
        assert issubclass(exc, OpenQuantError)
    assert issubclass(OpenQuantError, Exception)


def test_logging_config_and_logger() -> None:
    configure_logging("INFO")
    log = get_logger("openquant.test")
    # calling it should not raise
    log.info("phase0_smoke", ok=True)
