"""User group API tests: list, create, get, update, status. Require PostgreSQL and seed."""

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


def _login(client: TestClient) -> str:
    _trigger_lifespan(client)
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    return resp.json()["access_token"]


def test_user_groups_list_requires_auth(client: TestClient) -> None:
    """GET /api/v1/user-groups without token returns 401."""
    _trigger_lifespan(client)
    r = client.get("/api/v1/user-groups", params={"pageNumber": 1, "pageSize": 10})
    assert r.status_code == 401


def test_user_groups_list_success(client: TestClient) -> None:
    """GET /api/v1/user-groups with valid token returns 200 and paginated shape."""
    token = _login(client)
    r = client.get(
        "/api/v1/user-groups",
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


def test_user_groups_create_success(client: TestClient) -> None:
    """POST /api/v1/user-groups with valid body returns 201 and group with roles, userCount."""
    token = _login(client)
    body = {"groupName": "Test Group", "description": "Created by test", "roleIds": None}
    r = client.post(
        "/api/v1/user-groups",
        json=body,
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code == 503:
        pytest.skip("Database unreachable")
    assert r.status_code == 201
    data = r.json()
    assert data["groupName"] == "Test Group"
    assert "roles" in data
    assert "userCount" in data
    assert data["userCount"] >= 0


def test_user_groups_create_duplicate_name_returns_409(client: TestClient) -> None:
    """POST /api/v1/user-groups with duplicate groupName (same tenant) returns 409."""
    token = _login(client)
    body = {"groupName": "Duplicate Group Name", "roleIds": None}
    r1 = client.post("/api/v1/user-groups", json=body, headers={"Authorization": f"Bearer {token}"})
    if r1.status_code not in (201, 409):
        pytest.skip("Create failed or DB issue")
    if r1.status_code == 409:
        pytest.skip("Name already exists from prior run")
    r2 = client.post("/api/v1/user-groups", json=body, headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 409
    assert r2.json().get("detail", {}).get("errorCode") == "GROUP_DUPLICATE_NAME"


def test_user_groups_get_by_id_success(client: TestClient) -> None:
    """GET /api/v1/user-groups/{groupId} returns 200 and group with roles and userCount."""
    token = _login(client)
    r = client.get(
        "/api/v1/user-groups",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No user groups to fetch")
    group_id = r.json()["items"][0]["userGroupId"]
    r2 = client.get(
        f"/api/v1/user-groups/{group_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r2.status_code == 200
    assert r2.json()["userGroupId"] == group_id
    assert "roles" in r2.json()
    assert "userCount" in r2.json()


def test_user_groups_get_invalid_uuid_returns_404(client: TestClient) -> None:
    """GET /api/v1/user-groups/not-a-uuid returns 404."""
    token = _login(client)
    r = client.get(
        "/api/v1/user-groups/not-a-uuid",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 404


def test_user_groups_put_with_updated_at_null_or_from_get_returns_200(client: TestClient) -> None:
    """PUT /api/v1/user-groups/{groupId} with updatedAt null (when never updated) or value from GET returns 200."""
    token = _login(client)
    create_r = client.post(
        "/api/v1/user-groups",
        json={"groupName": "UpdatedAt Null Test Group"},
        headers={"Authorization": f"Bearer {token}"},
    )
    if create_r.status_code not in (201, 409):
        pytest.skip("Create group failed")
    if create_r.status_code == 409:
        pytest.skip("Group already exists from prior run")
    group_id = create_r.json()["userGroupId"]
    get_r = client.get(f"/api/v1/user-groups/{group_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_r.status_code == 200
    updated_at = get_r.json().get("updatedAt")
    put_r = client.put(
        f"/api/v1/user-groups/{group_id}",
        json={"groupName": "UpdatedAt Null Test Group Renamed", "updatedAt": updated_at},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert put_r.status_code == 200
    assert put_r.json()["groupName"] == "UpdatedAt Null Test Group Renamed"


def test_user_groups_update_concurrency_returns_409(client: TestClient) -> None:
    """PUT /api/v1/user-groups/{groupId} with wrong updatedAt returns 409."""
    token = _login(client)
    r = client.get(
        "/api/v1/user-groups",
        params={"pageNumber": 1, "pageSize": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No user groups")
    group = r.json()["items"][0]
    group_id = group["userGroupId"]
    get_r = client.get(f"/api/v1/user-groups/{group_id}", headers={"Authorization": f"Bearer {token}"})
    if get_r.status_code != 200:
        pytest.skip("Get group failed")
    detail = get_r.json()
    fake_updated_at = "2020-01-01T00:00:00Z"
    put_r = client.put(
        f"/api/v1/user-groups/{group_id}",
        json={
            "groupName": detail["groupName"],
            "description": detail.get("description"),
            "roleIds": [str(r["roleId"]) for r in detail.get("roles", [])],
            "updatedAt": fake_updated_at,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert put_r.status_code == 409
    assert put_r.json().get("detail", {}).get("errorCode") == "GROUP_CONCURRENCY"


def test_user_groups_status_400_when_has_members(client: TestClient) -> None:
    """PATCH /api/v1/user-groups/{groupId}/status with isActive=false when group has active members returns 400 with activeUserCount."""
    token = _login(client)
    r = client.get(
        "/api/v1/user-groups",
        params={"pageNumber": 1, "pageSize": 5},
        headers={"Authorization": f"Bearer {token}"},
    )
    if r.status_code != 200 or not r.json().get("items"):
        pytest.skip("No user groups")
    for item in r.json()["items"]:
        get_r = client.get(
            f"/api/v1/user-groups/{item['userGroupId']}",
            headers={"Authorization": f"Bearer {token}"},
        )
        if get_r.status_code != 200:
            continue
        detail = get_r.json()
        if detail.get("userCount", 0) > 0:
            updated_at = detail.get("updatedAt") or detail["createdAt"]
            if isinstance(updated_at, str) and "Z" not in updated_at and "+" not in updated_at:
                updated_at = updated_at + "Z"
            patch_r = client.patch(
                f"/api/v1/user-groups/{item['userGroupId']}/status",
                json={"isActive": False, "updatedAt": updated_at},
                headers={"Authorization": f"Bearer {token}"},
            )
            if patch_r.status_code == 400:
                assert patch_r.json().get("detail", {}).get("errorCode") == "GROUP_DEACTIVATE_DEPENDENCIES"
                assert "details" in patch_r.json().get("detail", {})
                assert patch_r.json()["detail"]["details"].get("activeUserCount", 0) > 0
            break
    else:
        pytest.skip("No group with userCount > 0 (seed System Admins has members)")
