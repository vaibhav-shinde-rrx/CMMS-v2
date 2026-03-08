"""Test health endpoints."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_liveness_returns_200() -> None:
    """GET /health returns 200 and optional JSON."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "ok"


def test_health_ready_returns_200_when_db_up() -> None:
    """GET /ready returns 200 when DB is reachable (mocked)."""
    conn = AsyncMock()
    conn.execute = AsyncMock()
    cm = AsyncMock()
    cm.__aenter__.return_value = conn
    cm.__aexit__.return_value = None
    with patch("app.api.health.engine") as mock_engine:
        mock_engine.connect.return_value = cm
        response = client.get("/ready")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "ready"


def test_health_ready_returns_503_when_db_unreachable() -> None:
    """GET /ready returns 503 when DB is unreachable."""
    cm = AsyncMock()
    cm.__aenter__.side_effect = Exception("connection refused")
    with patch("app.api.health.engine") as mock_engine:
        mock_engine.connect.return_value = cm
        response = client.get("/ready")
    assert response.status_code == 503
    data = response.json()
    assert data.get("status") == "unavailable"
