"""Cross-module interface protocols.

Concrete implementations are injected at composition time.
See ADR-0001 (modular monolith) and ADR-0006 (tech earns its place).
"""

from __future__ import annotations

from datetime import date
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class DataConnector(Protocol):
    name: str

    def fetch(
        self,
        symbols: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[dict[str, Any]]: ...


@runtime_checkable
class StorageWriter(Protocol):
    layer: str

    def write(self, records: list[dict[str, Any]]) -> int: ...


@runtime_checkable
class ModelPredictor(Protocol):
    name: str
    version: str

    def predict(self, features: dict[str, Any]) -> dict[str, Any]: ...


@runtime_checkable
class Strategy(Protocol):
    name: str

    def generate_signals(self, data: Any) -> Any: ...
