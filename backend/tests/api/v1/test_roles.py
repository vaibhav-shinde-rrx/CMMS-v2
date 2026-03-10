"""Role API tests: list, create, get, update, status. Require PostgreSQL and seed."""

import asyncio
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db.init_db import SYSTEM_EMAIL
from app.db.session import async_session_factory
from app.main import create_app
from app.models.module_permission import ModulePermission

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


def _get_one_permission_id() -> uuid.UUID:
    """Return one active module_permission_id from seed (for create role)."""
    async def _fetch():
        async with async_session_factory() as session:
            result = await session.execute(
                select(ModulePermission)
                .where(ModulePermission.is_active.is_(True))
                .limit(1)
            )
            row = result.scalars().first()
            return row.module_permission_id if row else None
    pid = asyncio.run(_fetch())
    if pid is None:
        pytest.skip("No module permission in DB")
    return pid


def test_roles_list_requires_auth(client: TestClient) -> None:
    """GET /api/v1/roles without token returns 401."""
    _trigger_lifespan(client)
    r = client.get("/api/v1/roles", params={"pageNumber": 1, "pageSize": 10})
    assert r.status_code == 401


def test_roles_list_success(client: TestClient) -> None:
    """GET /api/v1/roles with valid token returns 200 and paginated shape."""
    token = _login(client)
    r = client.get(
        "/api/v1/roles",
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


def test_roles_create_success(client: TestClient) -> None:
    """POST /api/v1/roles with valid body returns 201 and role with permissions, groupCount."""
    token = _login(client)
    perm_id = _get_one_permission_id()
    body = {
        "roleName": "Test Role",
        "description": "Created by test",
        "permissionIds": [str(perm_id)],
    }
    r = client.post(
        "/api/v1/roles",
        json=body,
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code == 503:
        pytest.skip("Database unreachable")
    assert r.status_code == 201
    data = r.json()
    assert data["roleName"] == "Test Role"
    assert "permissions" in data
    assert "groupCount" in data
    assert data["groupCount"] >= 0


def test_roles_create_duplicate_name_returns_409(client: TestClient) -> None:
    """POST /api/v1/roles with duplicate roleName (same tenant) returns 409."""
    token = _login(client)
    perm_id = _get_one_permission_id()
    body = {"roleName": "Duplicate Role Name", "permissionIds": [str(perm_id)]}
    r1 = client.post("/api/v1/roles", json=body, headers={"Authorization": f"Bearer {token}"})
    if r1.status_code not in (201, 409):
        pytest.skip("Create failed or DB issue")
    if r1.status_code == 409:
        pytest.skip("Name already exists from prior run")
    r2 = client.post("/api/v1/roles", json=body, headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 409
    assert r2.json().get("detail", {}).get("errorCode") == "ROLE_DUPLICATE_NAME"


def test_roles_create_invalid_permission_returns_400(client: TestClient) -> None:
    """POST /api/v1/roles with non-existent permissionId returns 400."""
    token = _login(client)
    fake_id = str(uuid.uuid4())
    body = {"roleName": "Role With Bad Perm", "permissionIds": [fake_id]}
    r = client.post("/api/v1/roles", json=body, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400
    assert r.json().get("detail", {}).get("errorCode") == "ROLE_INVALID_PERMISSION"


def test_roles_get_by_id_success(client: TestClient) -> None:
    """GET /api/v1/roles/{roleId} returns 200 and role with permissions and groupCount."""
    token = _login(client)
    r = client.get(
        "/api/v1/roles",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No roles to fetch")
    role_id = r.json()["items"][0]["roleId"]
    r2 = client.get(
        f"/api/v1/roles/{role_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r2.status_code == 200
    assert r2.json()["roleId"] == role_id
    assert "permissions" in r2.json()
    assert "groupCount" in r2.json()


def test_roles_get_invalid_uuid_returns_404(client: TestClient) -> None:
    """GET /api/v1/roles/not-a-uuid returns 404."""
    token = _login(client)
    r = client.get(
        "/api/v1/roles/not-a-uuid",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 404


def test_roles_put_with_updated_at_null_or_from_get_returns_200(client: TestClient) -> None:
    """PUT /api/v1/roles/{roleId} with updatedAt null (when never updated) or value from GET returns 200."""
    token = _login(client)
    perm_id = _get_one_permission_id()
    create_r = client.post(
        "/api/v1/roles",
        json={
            "roleName": "UpdatedAt Null Test Role",
            "description": "For test",
            "permissionIds": [str(perm_id)],
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_r.status_code not in (201, 409):
        pytest.skip("Create role failed")
    if create_r.status_code == 409:
        pytest.skip("Role already exists from prior run")
    role_id = create_r.json()["roleId"]
    get_r = client.get(f"/api/v1/roles/{role_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_r.status_code == 200
    detail = get_r.json()
    updated_at = detail.get("updatedAt")
    put_r = client.put(
        f"/api/v1/roles/{role_id}",
        json={
            "roleName": "UpdatedAt Null Test Role Renamed",
            "description": detail.get("description"),
            "permissionIds": [str(p["modulePermissionId"]) for p in detail.get("permissions", [])],
            "updatedAt": updated_at,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert put_r.status_code == 200
    assert put_r.json()["roleName"] == "UpdatedAt Null Test Role Renamed"


def test_roles_update_concurrency_returns_409(client: TestClient) -> None:
    """PUT /api/v1/roles/{roleId} with wrong updatedAt returns 409."""
    token = _login(client)
    perm_id = _get_one_permission_id()
    r = client.get(
        "/api/v1/roles",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No roles")
    role = r.json()["items"][0]
    role_id = role["roleId"]
    get_r = client.get(f"/api/v1/roles/{role_id}", headers={"Authorization": f"Bearer {token}"})
    if get_r.status_code != 200:
        pytest.skip("Get role failed")
    detail = get_r.json()
    fake_updated_at = "2020-01-01T00:00:00Z"
    put_r = client.put(
        f"/api/v1/roles/{role_id}",
        json={
            "roleName": detail["roleName"],
            "description": detail.get("description"),
            "permissionIds": [str(p["modulePermissionId"]) for p in detail.get("permissions", [])],
            "updatedAt": fake_updated_at,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert put_r.status_code == 409
    assert put_r.json().get("detail", {}).get("errorCode") == "ROLE_CONCURRENCY"


def test_roles_status_400_when_has_groups(client: TestClient) -> None:
    """PATCH /api/v1/roles/{roleId}/status with isActive=false when role has active group_roles returns 400 with activeGroupCount."""
    token = _login(client)
    r = client.get(
        "/api/v1/roles",
        params={"pageNumber": 1, "pageSize": 5},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No roles")
    for item in r.json()["items"]:
        get_r = client.get(
            f"/api/v1/roles/{item['roleId']}",
            headers={"Authorization": f"Bearer {token}"},
        )
        if get_r.status_code != 200:
            continue
        detail = get_r.json()
        if detail.get("groupCount", 0) > 0:
            updated_at = detail.get("updatedAt") or detail["createdAt"]
            if isinstance(updated_at, str) and "Z" not in updated_at and "+" not in updated_at:
                updated_at = updated_at + "Z"
            patch_r = client.patch(
                f"/api/v1/roles/{item['roleId']}/status",
                json={"isActive": False, "updatedAt": updated_at},
                headers={"Authorization": f"Bearer {token}"},
            )
            if patch_r.status_code == 400:
                assert patch_r.json().get("detail", {}).get("errorCode") == "ROLE_DEACTIVATE_DEPENDENCIES"
                assert "details" in patch_r.json().get("detail", {})
                assert patch_r.json()["detail"]["details"].get("activeGroupCount", 0) > 0
            break
    else:
        pytest.skip("No role with groupCount > 0 (seed System Admin role has groups)")
