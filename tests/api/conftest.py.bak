"""Shared fixtures for API tests: TestClient with auth override."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from openquant.api.auth import get_current_user
from openquant.api.main import app


def _override_user() -> dict:
    """Bypass JWT auth for API tests — returns a fake authenticated user."""
    return {
        "id": 1,
        "username": "testuser",
        "email": "test@example.com",
        "role": "user",
        "is_active": True,
    }


@pytest.fixture(scope="session")
def client() -> TestClient:
    """Session-scoped TestClient with auth overridden.

    Critical: set dependency_overrides BEFORE entering TestClient
    (startup events run on __enter__) and clear it after.
    """
    app.dependency_overrides[get_current_user] = _override_user
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def anon_client() -> TestClient:
    """Client without auth override — for testing 401 responses."""
    return TestClient(app)
