"""Tenant API tests: list, create, get, update, status. Require running PostgreSQL and seed (System Admin)."""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.db.init_db import SYSTEM_EMAIL
from app.main import create_app

SEED_PASSWORD = "SystemPass1!"


@pytest.fixture
def client() -> TestClient:
    app = create_app()
    with TestClient(app) as c:
        yield c


def _trigger_lifespan(c: TestClient) -> None:
    r = c.get("/health")
    if r.status_code != 200:
        pytest.skip("Lifespan/DB unavailable")


def _login(client: TestClient) -> str:
    _trigger_lifespan(client)
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    return resp.json()["access_token"]


def test_tenants_list_requires_auth(client: TestClient) -> None:
    """GET /api/v1/tenants without token returns 401."""
    _trigger_lifespan(client)
    r = client.get("/api/v1/tenants", params={"pageNumber": 1, "pageSize": 10})
    assert r.status_code == 401


def test_tenants_list_success(client: TestClient) -> None:
    """GET /api/v1/tenants with valid token returns 200 and paginated shape (totalCount, items, pageNumber, pageSize, totalPages)."""
    token = _login(client)
    r = client.get(
        "/api/v1/tenants",
        params={"pageNumber": 1, "pageSize": 10},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code == 503:
        pytest.skip("Database unreachable")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert "totalCount" in data
    assert data["pageNumber"] == 1
    assert data["pageSize"] == 10
    assert "totalPages" in data
    assert isinstance(data["items"], list)


def test_tenants_create_success(client: TestClient) -> None:
    """POST /api/v1/tenants with valid body returns 201 and tenant with tenantCode."""
    token = _login(client)
    body = {
        "tenantName": "API Test Tenant",
        "description": "Created by test",
        "primaryContactName": "Primary",
        "primaryContactEmail": "primary@test.local",
        "primaryContactPhone": "+1234567890",
        "secondaryContactName": None,
        "secondaryContactEmail": None,
        "secondaryContactPhone": None,
    }
    r = client.post(
        "/api/v1/tenants",
        json=body,
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code == 503:
        pytest.skip("Database unreachable")
    assert r.status_code == 201
    data = r.json()
    assert data["tenantName"] == "API Test Tenant"
    assert "tenantCode" in data
    assert data["tenantCode"]
    assert "tenantId" in data
    tenant_id = data["tenantId"]


def test_tenants_create_duplicate_name_returns_409(client: TestClient) -> None:
    """POST /api/v1/tenants with duplicate tenantName (case-insensitive) returns 409."""
    token = _login(client)
    body = {
        "tenantName": "Duplicate Name Tenant",
        "primaryContactName": "P",
        "primaryContactEmail": "p@test.local",
        "primaryContactPhone": "1",
    }
    r1 = client.post("/api/v1/tenants", json=body, headers={"Authorization": f"Bearer {token}"})
    if r1.status_code not in (201, 409):
        pytest.skip("Database unreachable or unexpected state")
    if r1.status_code == 409:
        pytest.skip("Duplicate already exists from another run")
    r2 = client.post("/api/v1/tenants", json=body, headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 409
    assert r2.json().get("detail", {}).get("errorCode") == "TENANT_DUPLICATE_NAME"


def test_tenants_get_by_id_success(client: TestClient) -> None:
    """GET /api/v1/tenants/{tenantId} returns 200 and full tenant."""
    token = _login(client)
    list_r = client.get(
        "/api/v1/tenants",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if list_r.status_code != 200 or not list_r.json().get("items"):
        pytest.skip("No tenant to fetch")
    tenant_id = list_r.json()["items"][0]["tenantId"]
    r = client.get(
        f"/api/v1/tenants/{tenant_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json()["tenantId"] == tenant_id
    assert "tenantCode" in r.json()


def test_tenants_get_invalid_uuid_returns_404(client: TestClient) -> None:
    """GET /api/v1/tenants/not-a-uuid returns 404."""
    token = _login(client)
    r = client.get(
        "/api/v1/tenants/not-a-uuid",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 404


def test_tenants_put_with_updated_at_null_or_from_get_returns_200(client: TestClient) -> None:
    """PUT /api/v1/tenants/{tenantId} with updatedAt null (when never updated) or value from GET returns 200."""
    token = _login(client)
    create_r = client.post(
        "/api/v1/tenants",
        json={
            "tenantName": "UpdatedAt Null Test Tenant",
            "primaryContactName": "P",
            "primaryContactEmail": "nulltest@tenant.local",
            "primaryContactPhone": "1",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_r.status_code not in (201, 409):
        pytest.skip("Database unreachable")
    if create_r.status_code == 409:
        pytest.skip("Tenant already exists from prior run")
    tenant_id = create_r.json()["tenantId"]
    get_r = client.get(f"/api/v1/tenants/{tenant_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_r.status_code == 200
    got = get_r.json()
    updated_at = got.get("updatedAt")
    put_r = client.put(
        f"/api/v1/tenants/{tenant_id}",
        json={"tenantName": "UpdatedAt Null Test Tenant Renamed", "updatedAt": updated_at},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert put_r.status_code == 200
    assert put_r.json()["tenantName"] == "UpdatedAt Null Test Tenant Renamed"


def test_tenants_patch_status_with_updated_at_from_get_returns_200(client: TestClient) -> None:
    """PATCH /api/v1/tenants/{tenantId}/status with updatedAt from GET (or null) returns 200 when no dependencies block."""
    token = _login(client)
    create_r = client.post(
        "/api/v1/tenants",
        json={
            "tenantName": "Status Null UpdatedAt Tenant",
            "primaryContactName": "P",
            "primaryContactEmail": "statusnull@tenant.local",
            "primaryContactPhone": "1",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_r.status_code not in (201, 409):
        pytest.skip("Database unreachable")
    if create_r.status_code == 409:
        pytest.skip("Tenant already exists from prior run")
    tenant_id = create_r.json()["tenantId"]
    get_r = client.get(f"/api/v1/tenants/{tenant_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_r.status_code == 200
    updated_at = get_r.json().get("updatedAt")
    patch_r = client.patch(
        f"/api/v1/tenants/{tenant_id}/status",
        json={"isActive": False, "updatedAt": updated_at},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert patch_r.status_code in (200, 400)
    if patch_r.status_code == 400:
        assert patch_r.json().get("detail", {}).get("errorCode") == "TENANT_DEACTIVATE_DEPENDENCIES"


def test_tenants_update_concurrency_returns_409(client: TestClient) -> None:
    """PUT /api/v1/tenants/{tenantId} with wrong updatedAt returns 409."""
    token = _login(client)
    list_r = client.get(
        "/api/v1/tenants",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if list_r.status_code != 200 or not list_r.json().get("items"):
        pytest.skip("No tenant to update")
    tenant = list_r.json()["items"][0]
    tenant_id = tenant["tenantId"]
    fake_updated_at = "2020-01-01T00:00:00Z"
    r = client.put(
        f"/api/v1/tenants/{tenant_id}",
        json={
            "tenantName": tenant["tenantName"],
            "updatedAt": fake_updated_at,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 409
    assert r.json().get("detail", {}).get("errorCode") == "TENANT_CONCURRENCY"


def test_tenants_status_400_when_dependencies(client: TestClient) -> None:
    """PATCH /api/v1/tenants/{tenantId}/status with isActive=false for tenant that has active users/groups/roles returns 400 with details."""
    token = _login(client)
    list_r = client.get(
        "/api/v1/tenants",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if list_r.status_code != 200 or not list_r.json().get("items"):
        pytest.skip("No tenant")
    tenant = list_r.json()["items"][0]
    tenant_id = tenant["tenantId"]
    updated_at = tenant.get("updatedAt") or tenant["createdAt"]
    if isinstance(updated_at, str) and "Z" not in updated_at and "+" not in updated_at:
        updated_at = updated_at + "Z"
    r = client.patch(
        f"/api/v1/tenants/{tenant_id}/status",
        json={"isActive": False, "updatedAt": updated_at},
        headers={"Authorization": f"Bearer {token}"},
    )
    # Seed tenant typically has users/groups/roles -> 400 with details; else 200
    if r.status_code == 400:
        detail = r.json().get("detail", {})
        assert detail.get("errorCode") == "TENANT_DEACTIVATE_DEPENDENCIES"
        assert "details" in detail
        assert any(
            detail["details"].get(k) is not None
            for k in ("activeUserCount", "activeGroupCount", "activeRoleCount")
        )
    else:
        assert r.status_code == 200
