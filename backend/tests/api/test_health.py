"""Test health endpoints."""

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


def test_health_ready_returns_200() -> None:
    """GET /ready returns 200 (stub in Phase 1)."""
    response = client.get("/ready")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "ready"
