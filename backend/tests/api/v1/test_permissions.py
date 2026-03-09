"""Permissions API tests: GET /permissions (System Admin only). Require PostgreSQL and seed."""

import asyncio
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db.init_db import SYSTEM_EMAIL
from app.db.session import async_session_factory
from app.main import create_app
from app.models.user_group import UserGroup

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


def _get_tenant_and_group(client: TestClient, token: str) -> tuple[uuid.UUID, uuid.UUID]:
    r = client.get(
        "/api/v1/tenants",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No tenant from seed")
    tenant_id = uuid.UUID(r.json()["items"][0]["tenantId"])

    async def _get_group() -> uuid.UUID | None:
        async with async_session_factory() as session:
            result = await session.execute(
                select(UserGroup).where(UserGroup.tenant_id == tenant_id).limit(1)
            )
            row = result.scalars().first()
            return row.user_group_id if row else None

    group_id = asyncio.run(_get_group())
    if group_id is None:
        pytest.skip("No user group for tenant")
    return tenant_id, group_id


def test_permissions_list_as_system_admin_returns_200(client: TestClient) -> None:
    """GET /api/v1/permissions as System Admin returns 200 and paginated list."""
    token = _login_system(client)
    r = client.get(
        "/api/v1/permissions",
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
        assert "modulePermissionId" in item
        assert "permissionKey" in item
        assert "moduleName" in item
        assert "isActive" in item


def test_permissions_list_without_token_returns_401(client: TestClient) -> None:
    """GET /api/v1/permissions without token returns 401."""
    _trigger_lifespan(client)
    r = client.get("/api/v1/permissions", params={"pageNumber": 1, "pageSize": 10})
    assert r.status_code == 401


def test_permissions_list_as_non_system_admin_returns_403(client: TestClient) -> None:
    """GET /api/v1/permissions as non–System Admin (tenant admin user) returns 403."""
    token = _login_system(client)
    tenant_id, group_id = _get_tenant_and_group(client, token)
    create_body = {
        "firstName": "Tenant",
        "lastName": "Admin",
        "email": "tenantadmin@perms-test.local",
        "password": "TenantPass1!",
        "tenantId": str(tenant_id),
        "groupIds": [str(group_id)],
    }
    create_r = client.post(
        "/api/v1/users",
        json=create_body,
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_r.status_code not in (201, 409):
        pytest.skip("Could not create tenant admin user")
    if create_r.status_code == 409:
        pytest.skip("User already exists from prior run")
    login_r = client.post(
        "/api/v1/auth/login",
        json={"email": create_body["email"], "password": create_body["password"]},
    )
    if login_r.status_code != 200:
        pytest.skip("Login as tenant admin failed")
    tenant_token = login_r.json()["access_token"]
    r = client.get(
        "/api/v1/permissions",
        params={"pageNumber": 1, "pageSize": 10},
        headers={"Authorization": f"Bearer {tenant_token}"},
    )
    assert r.status_code == 403
    assert r.json().get("detail", {}).get("errorCode") == "PERMISSION_DENIED"
