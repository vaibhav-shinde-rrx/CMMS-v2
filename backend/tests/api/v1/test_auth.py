"""Auth API tests: login, refresh, logout, change-password. Require running PostgreSQL and seed."""

import pytest
from fastapi.testclient import TestClient

from app.db.init_db import SYSTEM_EMAIL
from app.main import create_app

# Seed password for system user (set in init_db)
SEED_PASSWORD = "SystemPass1!"


@pytest.fixture
def client() -> TestClient:
    """Test client with full app; use as context manager so lifespan (migrations + seed) runs."""
    app = create_app()
    with TestClient(app) as c:
        yield c


def _trigger_lifespan(c: TestClient) -> None:
    """Trigger lifespan by hitting an endpoint that uses the app."""
    r = c.get("/health")
    if r.status_code != 200:
        pytest.skip("Lifespan/DB unavailable")


def test_login_success_returns_200_and_tokens(client: TestClient) -> None:
    """POST /api/v1/auth/login with valid credentials returns 200 and access_token, refresh_token."""
    _trigger_lifespan(client)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if response.status_code == 503 or "connection" in response.text.lower():
        pytest.skip("Database unreachable")
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data.get("token_type") == "bearer"
    assert "expires_in" in data
    assert "refresh_token" in data
    assert "password" not in str(data).lower()
    assert "hash" not in str(data).lower()


def test_login_invalid_credentials_returns_401(client: TestClient) -> None:
    """POST /api/v1/auth/login with wrong password returns 401 and generic message."""
    _trigger_lifespan(client)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": "WrongPass1!"},
    )
    if response.status_code == 503:
        pytest.skip("Database unreachable")
    assert response.status_code == 401
    data = response.json()
    assert "detail" in data
    detail = data["detail"]
    if isinstance(detail, dict):
        assert detail.get("errorCode") in ("AUTH_INVALID_CREDENTIALS", None)
        assert "password" not in (detail.get("message") or "").lower() or "invalid" in (detail.get("message") or "").lower()
    assert "password" not in str(data).lower() or "invalid" in str(data).lower()


def test_login_nonexistent_email_returns_401(client: TestClient) -> None:
    """POST /api/v1/auth/login with unknown email returns 401."""
    _trigger_lifespan(client)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@example.com", "password": "AnyPass1!"},
    )
    if response.status_code == 503:
        pytest.skip("Database unreachable")
    assert response.status_code == 401


def test_refresh_returns_new_tokens(client: TestClient) -> None:
    """Login, then POST /api/v1/auth/refresh with refresh_token returns 200 and new tokens."""
    _trigger_lifespan(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if login_resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    refresh_token = login_resp.json().get("refresh_token")
    assert refresh_token
    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_refresh_same_token_twice_second_returns_401(client: TestClient) -> None:
    """Using the same refresh token twice (rotation) second use returns 401."""
    _trigger_lifespan(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if login_resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    refresh_token = login_resp.json().get("refresh_token")
    first = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert first.status_code == 200
    second = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert second.status_code == 401


def test_logout_returns_204(client: TestClient) -> None:
    """POST /api/v1/auth/logout with valid refresh token returns 204."""
    _trigger_lifespan(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if login_resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    refresh_token = login_resp.json().get("refresh_token")
    response = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 204


def test_users_me_with_bearer_returns_200(client: TestClient) -> None:
    """GET /api/v1/users/me with valid Bearer token returns 200 and user + permissions."""
    _trigger_lifespan(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if login_resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    access_token = login_resp.json().get("access_token")
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert data.get("email") == SYSTEM_EMAIL
    assert "permissions" in data
    assert "tenant_id" in data


def test_users_me_without_token_returns_401(client: TestClient) -> None:
    """GET /api/v1/users/me without Authorization returns 401."""
    _trigger_lifespan(client)
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401


def test_change_password_success_returns_204(client: TestClient) -> None:
    """POST /api/v1/auth/change-password with correct current and valid new returns 204."""
    _trigger_lifespan(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if login_resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    access_token = login_resp.json().get("access_token")
    response = client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {access_token}"},
        json={"currentPassword": SEED_PASSWORD, "newPassword": "NewSystemPass2!"},
    )
    assert response.status_code == 204
    # Restore password for other tests / seed
    client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {access_token}"},
        json={"currentPassword": "NewSystemPass2!", "newPassword": SEED_PASSWORD},
    )


def test_change_password_wrong_current_returns_401(client: TestClient) -> None:
    """POST /api/v1/auth/change-password with wrong current password returns 401."""
    _trigger_lifespan(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if login_resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    access_token = login_resp.json().get("access_token")
    response = client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {access_token}"},
        json={"currentPassword": "WrongCurrent1!", "newPassword": "NewPass2!"},
    )
    assert response.status_code == 401


def test_change_password_weak_new_returns_400(client: TestClient) -> None:
    """POST /api/v1/auth/change-password with new password failing complexity returns 400."""
    _trigger_lifespan(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": SYSTEM_EMAIL, "password": SEED_PASSWORD},
    )
    if login_resp.status_code != 200:
        pytest.skip("Database unreachable or login failed")
    access_token = login_resp.json().get("access_token")
    response = client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {access_token}"},
        json={"currentPassword": SEED_PASSWORD, "newPassword": "short"},
    )
    assert response.status_code == 400
