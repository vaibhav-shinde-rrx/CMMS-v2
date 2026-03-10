"""User management API tests: list, create, get, update, status. Require PostgreSQL and seed."""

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


def _login(client: TestClient) -> str:
    _trigger_lifespan(client)
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    return resp.json()["access_token"]


def _get_first_tenant_and_group(client: TestClient) -> tuple[uuid.UUID, uuid.UUID]:
    """Return (tenant_id, group_id) from seed data. Requires login and list tenants."""
    token = _login(client)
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
        pytest.skip("No user group for tenant in seed")
    return tenant_id, group_id


def test_users_list_requires_auth(client: TestClient) -> None:
    """GET /api/v1/users without token returns 401."""
    _trigger_lifespan(client)
    r = client.get("/api/v1/users", params={"pageNumber": 1, "pageSize": 10})
    assert r.status_code == 401


def test_users_list_success(client: TestClient) -> None:
    """GET /api/v1/users with valid token returns 200 and paginated shape."""
    token = _login(client)
    r = client.get(
        "/api/v1/users",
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


def test_users_create_success(client: TestClient) -> None:
    """POST /api/v1/users with valid body returns 201 and user with groups (no password in response)."""
    token = _login(client)
    tenant_id, group_id = _get_first_tenant_and_group(client)
    body = {
        "firstName": "Test",
        "lastName": "User",
        "email": "testuser@example.com",
        "password": "TestPass1!",
        "tenantId": str(tenant_id),
        "groupIds": [str(group_id)],
    }
    r = client.post(
        "/api/v1/users",
        json=body,
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code == 503:
        pytest.skip("Database unreachable")
    assert r.status_code == 201
    data = r.json()
    assert data["email"] == "testuser@example.com"
    assert "password" not in str(data).lower()
    assert "hash" not in str(data).lower()
    assert "groups" in data
    assert "derivedRoles" in data


def test_users_create_duplicate_email_returns_409(client: TestClient) -> None:
    """POST /api/v1/users with existing email returns 409."""
    token = _login(client)
    tenant_id, group_id = _get_first_tenant_and_group(client)
    body = {
        "firstName": "Dup",
        "lastName": "User",
        "email": "duplicate@example.com",
        "password": "DupPass1!",
        "tenantId": str(tenant_id),
        "groupIds": [str(group_id)],
    }
    r1 = client.post("/api/v1/users", json=body, headers={"Authorization": f"Bearer {token}"})
    if r1.status_code not in (201, 409):
        pytest.skip("Create failed or DB issue")
    if r1.status_code == 409:
        pytest.skip("Email already exists from prior run")
    r2 = client.post("/api/v1/users", json=body, headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 409
    assert r2.json().get("detail", {}).get("errorCode") == "USER_DUPLICATE_EMAIL"


def test_users_get_by_id_success(client: TestClient) -> None:
    """GET /api/v1/users/{userId} returns 200 and user with groups and derivedRoles."""
    token = _login(client)
    r = client.get(
        "/api/v1/users",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No users to fetch")
    user_id = r.json()["items"][0]["userId"]
    r2 = client.get(
        f"/api/v1/users/{user_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r2.status_code == 200
    assert r2.json()["userId"] == user_id
    assert "groups" in r2.json()
    assert "derivedRoles" in r2.json()


def test_users_get_invalid_uuid_returns_404(client: TestClient) -> None:
    """GET /api/v1/users/not-a-uuid returns 404."""
    token = _login(client)
    r = client.get(
        "/api/v1/users/not-a-uuid",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 404


def test_users_put_with_updated_at_null_or_from_get_returns_200(client: TestClient) -> None:
    """PUT /api/v1/users/{userId} with updatedAt null (when never updated) or value from GET returns 200."""
    token = _login(client)
    tenant_id, group_id = _get_first_tenant_and_group(client)
    create_r = client.post(
        "/api/v1/users",
        json={
            "firstName": "UpdatedAt",
            "lastName": "NullUser",
            "email": "updatedat.null.user@test.local",
            "password": "UserPass1!",
            "tenantId": str(tenant_id),
            "groupIds": [str(group_id)],
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_r.status_code not in (201, 409):
        pytest.skip("Create user failed")
    if create_r.status_code == 409:
        pytest.skip("User already exists from prior run")
    user_id = create_r.json()["userId"]
    get_r = client.get(f"/api/v1/users/{user_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_r.status_code == 200
    updated_at = get_r.json().get("updatedAt")
    put_r = client.put(
        f"/api/v1/users/{user_id}",
        json={"firstName": "UpdatedAt", "lastName": "NullUser Renamed", "groupIds": [str(group_id)], "updatedAt": updated_at},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert put_r.status_code == 200
    assert put_r.json()["lastName"] == "NullUser Renamed"


def test_users_update_concurrency_returns_409(client: TestClient) -> None:
    """PUT /api/v1/users/{userId} with wrong updatedAt returns 409."""
    token = _login(client)
    r = client.get(
        "/api/v1/users",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No users")
    user = r.json()["items"][0]
    user_id = user["userId"]
    get_r = client.get(f"/api/v1/users/{user_id}", headers={"Authorization": f"Bearer {token}"})
    if get_r.status_code != 200:
        pytest.skip("Get user failed")
    detail = get_r.json()
    tenant_id, group_id = _get_first_tenant_and_group(client)
    fake_updated_at = "2020-01-01T00:00:00Z"
    put_r = client.put(
        f"/api/v1/users/{user_id}",
        json={
            "firstName": detail["firstName"],
            "lastName": detail.get("lastName"),
            "groupIds": [str(group_id)],
            "updatedAt": fake_updated_at,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert put_r.status_code == 409
    assert put_r.json().get("detail", {}).get("errorCode") == "USER_CONCURRENCY"


def test_users_set_status_success(client: TestClient) -> None:
    """PATCH /api/v1/users/{userId}/status returns 200."""
    token = _login(client)
    r = client.get(
        "/api/v1/users",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No users")
    user = r.json()["items"][0]
    user_id = user["userId"]
    get_r = client.get(f"/api/v1/users/{user_id}", headers={"Authorization": f"Bearer {token}"})
    if get_r.status_code != 200:
        pytest.skip("Get user failed")
    updated_at = get_r.json().get("updatedAt") or get_r.json()["createdAt"]
    if isinstance(updated_at, str) and "Z" not in updated_at and "+" not in updated_at:
        updated_at = updated_at + "Z"
    patch_r = client.patch(
        f"/api/v1/users/{user_id}/status",
        json={"isActive": True, "updatedAt": updated_at},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert patch_r.status_code == 200
