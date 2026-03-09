"""Audit logs API tests: GET /audit-logs. Tenant-scoped vs System Admin. Require PostgreSQL and seed."""

import uuid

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


def _login_system(client: TestClient) -> str:
    _trigger_lifespan(client)
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    return resp.json()["access_token"]


def test_audit_logs_list_requires_auth(client: TestClient) -> None:
    """GET /api/v1/audit-logs without token returns 401."""
    _trigger_lifespan(client)
    r = client.get("/api/v1/audit-logs", params={"pageNumber": 1, "pageSize": 10})
    assert r.status_code == 401


def test_audit_logs_list_as_system_admin_returns_200(client: TestClient) -> None:
    """GET /api/v1/audit-logs as System Admin returns 200 and paginated list."""
    token = _login_system(client)
    r = client.get(
        "/api/v1/audit-logs",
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
    for item in data.get("items", [])[:1]:
        assert "auditId" in item
        assert "entityName" in item
        assert "entityId" in item
        assert "actionType" in item
        assert "changedAt" in item
        assert "changedBy" in item


def test_audit_logs_list_with_entity_name_filter(client: TestClient) -> None:
    """GET /api/v1/audit-logs?entityName=TENANT returns 200 and only TENANT rows (if any)."""
    token = _login_system(client)
    r = client.get(
        "/api/v1/audit-logs",
        params={"pageNumber": 1, "pageSize": 10, "entityName": "TENANT"},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code == 503:
        pytest.skip("Database unreachable")
    assert r.status_code == 200
    data = r.json()
    for item in data.get("items", []):
        assert item["entityName"] == "TENANT"


def test_audit_logs_list_tenant_scoped_for_tenant_admin(client: TestClient) -> None:
    """GET /api/v1/audit-logs as Tenant Admin returns only that tenant's logs."""
    import asyncio
    from sqlalchemy import select
    from app.db.session import async_session_factory
    from app.models.user_group import UserGroup

    token = _login_system(client)
    tenants_r = client.get(
        "/api/v1/tenants",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if tenants_r.status_code != 200 or not tenants_r.json().get("items"):
        pytest.skip("No tenants")
    tenant_id = uuid.UUID(tenants_r.json()["items"][0]["tenantId"])

    async def _get_group():
        async with async_session_factory() as session:
            result = await session.execute(
                select(UserGroup).where(UserGroup.tenant_id == tenant_id).limit(1)
            )
            row = result.scalars().first()
            return row.user_group_id if row else None

    group_id = asyncio.run(_get_group())
    if group_id is None:
        pytest.skip("No user group")
    create_r = client.post(
        "/api/v1/users",
        json={
            "firstName": "Audit",
            "lastName": "Viewer",
            "email": "auditviewer@test.local",
            "password": "AuditPass1!",
            "tenantId": str(tenant_id),
            "groupIds": [str(group_id)],
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_r.status_code not in (201, 409):
        pytest.skip("Could not create tenant user")
    if create_r.status_code == 409:
        pytest.skip("User exists from prior run")
    login_r = client.post(
        "/api/v1/auth/login",
        json={"email": "auditviewer@test.local", "password": "AuditPass1!"},
    )
    if login_r.status_code != 200:
        pytest.skip("Login as tenant user failed")
    tenant_token = login_r.json()["access_token"]
    r = client.get(
        "/api/v1/audit-logs",
        params={"pageNumber": 1, "pageSize": 20},
        headers={"Authorization": f"Bearer {tenant_token}"},
    )
    assert r.status_code == 200
    data = r.json()
    for item in data.get("items", []):
        if item.get("tenantId") is not None:
            assert item["tenantId"] == str(tenant_id)
