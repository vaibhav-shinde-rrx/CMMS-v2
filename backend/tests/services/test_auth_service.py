"""Unit tests for AuthService with mocked repositories and session."""

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.models.user import User
from app.services.auth_service import (
    ChangePasswordError,
    LoginError,
    change_password,
    login,
    logout,
    refresh,
)


# Dummy hash used so we never call bcrypt in tests (avoids backend/version issues).
_DUMMY_HASH = "$2b$12$dummy.hash.for.unit.tests.no.real.bcrypt"


def _make_user(
    user_id: uuid.UUID | None = None,
    email: str = "test@example.com",
    is_active: bool = True,
    is_locked: bool = False,
    lockout_until=None,
    failed_login_attempts: int = 0,
    is_system_user: bool = False,
) -> User:
    u = User(
        user_id=user_id or uuid.uuid4(),
        email=email,
        first_name="Test",
        last_name="User",
        password_hash=_DUMMY_HASH,
        is_active=is_active,
        is_locked=is_locked,
        lockout_until=lockout_until,
        failed_login_attempts=failed_login_attempts,
        is_system_user=is_system_user,
    )
    return u


def _make_tenant(tenant_id: uuid.UUID | None = None, is_active: bool = True) -> MagicMock:
    t = MagicMock()
    t.tenant_id = tenant_id or uuid.uuid4()
    t.is_active = is_active
    return t


def _make_tenant_user(tenant_id: uuid.UUID, is_active: bool = True) -> MagicMock:
    tu = MagicMock()
    tu.tenant_id = tenant_id
    tu.is_active = is_active
    return tu


def _make_refresh_row(user_id: uuid.UUID, is_revoked: bool = False, expires_in_days: int = 7) -> MagicMock:
    row = MagicMock()
    row.user_id = user_id
    row.is_revoked = is_revoked
    row.expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)
    return row


@pytest.fixture
def mock_session() -> AsyncMock:
    return AsyncMock()


@pytest.mark.asyncio
async def test_login_success_returns_token_response(mock_session: AsyncMock) -> None:
    user = _make_user(email="u@x.com")
    tenant_id = uuid.uuid4()
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_email = AsyncMock(return_value=user)
    mock_user_repo.update = AsyncMock()
    mock_tenant_user_repo = AsyncMock()
    mock_tenant_user_repo.list_by_user = AsyncMock(
        return_value=[_make_tenant_user(tenant_id)]
    )
    mock_tenant_repo = AsyncMock()
    mock_tenant_repo.get_by_id = AsyncMock(return_value=_make_tenant(tenant_id))
    mock_refresh_repo = AsyncMock()
    mock_refresh_repo.create = AsyncMock(return_value=MagicMock())
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.TenantUserRepository", return_value=mock_tenant_user_repo),
        patch("app.services.auth_service.TenantRepository", return_value=mock_tenant_repo),
        patch("app.services.auth_service.RefreshTokenRepository", return_value=mock_refresh_repo),
        patch("app.services.auth_service.log_auth_event", new_callable=AsyncMock),
        patch("app.services.auth_service.resolve_permissions_for_user_in_tenant", new_callable=AsyncMock, return_value=["TENANT_VIEW"]),
        patch("app.services.auth_service.verify_password", return_value=True),
    ):
        result = await login(mock_session, "u@x.com", "Pass1!")
    assert result.access_token
    assert result.token_type == "bearer"
    assert result.refresh_token
    assert result.expires_in > 0
    mock_user_repo.update.assert_called_once()
    mock_refresh_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_login_user_not_found_raises_login_error(mock_session: AsyncMock) -> None:
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_email = AsyncMock(return_value=None)
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.log_auth_event", new_callable=AsyncMock),
    ):
        with pytest.raises(LoginError) as exc_info:
            await login(mock_session, "nobody@x.com", "any")
    assert exc_info.value.http_status == 401
    assert "Invalid" in exc_info.value.message


@pytest.mark.asyncio
async def test_login_wrong_password_raises_login_error(mock_session: AsyncMock) -> None:
    user = _make_user(email="u@x.com")
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_email = AsyncMock(return_value=user)
    mock_user_repo.update = AsyncMock()
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.log_auth_event", new_callable=AsyncMock),
        patch("app.services.auth_service.verify_password", return_value=False),
    ):
        with pytest.raises(LoginError) as exc_info:
            await login(mock_session, "u@x.com", "WrongPass1!")
    assert exc_info.value.http_status == 401
    mock_user_repo.update.assert_called_once()


@pytest.mark.asyncio
async def test_login_inactive_user_raises_login_error(mock_session: AsyncMock) -> None:
    user = _make_user(email="u@x.com", is_active=False)
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_email = AsyncMock(return_value=user)
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.log_auth_event", new_callable=AsyncMock),
    ):
        with pytest.raises(LoginError) as exc_info:
            await login(mock_session, "u@x.com", "Pass1!")
    assert exc_info.value.http_status == 401


@pytest.mark.asyncio
async def test_login_locked_user_raises_login_error(mock_session: AsyncMock) -> None:
    user = _make_user(
        email="u@x.com",
        is_locked=True,
        lockout_until=datetime.now(timezone.utc) + timedelta(minutes=10),
    )
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_email = AsyncMock(return_value=user)
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.log_auth_event", new_callable=AsyncMock),
    ):
        with pytest.raises(LoginError) as exc_info:
            await login(mock_session, "u@x.com", "Pass1!")
    assert exc_info.value.http_status == 401


@pytest.mark.asyncio
async def test_login_no_active_tenant_raises_403(mock_session: AsyncMock) -> None:
    user = _make_user(email="u@x.com")
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_email = AsyncMock(return_value=user)
    mock_tenant_user_repo = AsyncMock()
    mock_tenant_user_repo.list_by_user = AsyncMock(return_value=[])
    mock_tenant_repo = AsyncMock()
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.TenantUserRepository", return_value=mock_tenant_user_repo),
        patch("app.services.auth_service.TenantRepository", return_value=mock_tenant_repo),
        patch("app.services.auth_service.log_auth_event", new_callable=AsyncMock),
        patch("app.services.auth_service.verify_password", return_value=True),
    ):
        with pytest.raises(LoginError) as exc_info:
            await login(mock_session, "u@x.com", "Pass1!")
    assert exc_info.value.http_status == 403
    assert exc_info.value.error_code == "AUTH_FORBIDDEN"


@pytest.mark.asyncio
async def test_refresh_success_returns_new_tokens(mock_session: AsyncMock) -> None:
    user = _make_user(email="u@x.com")
    tenant_id = uuid.uuid4()
    refresh_row = _make_refresh_row(user.user_id)
    mock_refresh_repo = AsyncMock()
    mock_refresh_repo.get_by_token_hash = AsyncMock(return_value=refresh_row)
    mock_refresh_repo.revoke = AsyncMock()
    mock_refresh_repo.create = AsyncMock(return_value=MagicMock())
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_id = AsyncMock(return_value=user)
    mock_tenant_user_repo = AsyncMock()
    mock_tenant_user_repo.list_by_user = AsyncMock(return_value=[_make_tenant_user(tenant_id)])
    mock_tenant_repo = AsyncMock()
    mock_tenant_repo.get_by_id = AsyncMock(return_value=_make_tenant(tenant_id))
    with (
        patch("app.services.auth_service.RefreshTokenRepository", return_value=mock_refresh_repo),
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.TenantUserRepository", return_value=mock_tenant_user_repo),
        patch("app.services.auth_service.TenantRepository", return_value=mock_tenant_repo),
        patch("app.services.auth_service.resolve_permissions_for_user_in_tenant", new_callable=AsyncMock, return_value=[]),
    ):
        result = await refresh(mock_session, "some-refresh-token-plain")
    assert result.access_token
    assert result.refresh_token
    mock_refresh_repo.revoke.assert_called_once()
    mock_refresh_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_refresh_invalid_token_raises_login_error(mock_session: AsyncMock) -> None:
    mock_refresh_repo = AsyncMock()
    mock_refresh_repo.get_by_token_hash = AsyncMock(return_value=None)
    with patch("app.services.auth_service.RefreshTokenRepository", return_value=mock_refresh_repo):
        with pytest.raises(LoginError) as exc_info:
            await refresh(mock_session, "bad-token")
    assert exc_info.value.error_code == "AUTH_REFRESH_INVALID"


@pytest.mark.asyncio
async def test_logout_revokes_token(mock_session: AsyncMock) -> None:
    user_id = uuid.uuid4()
    row = _make_refresh_row(user_id, is_revoked=False)
    mock_refresh_repo = AsyncMock()
    mock_refresh_repo.get_by_token_hash = AsyncMock(return_value=row)
    mock_refresh_repo.revoke = AsyncMock()
    with (
        patch("app.services.auth_service.RefreshTokenRepository", return_value=mock_refresh_repo),
        patch("app.services.auth_service.log_auth_event", new_callable=AsyncMock),
    ):
        await logout(mock_session, "refresh-token")
    mock_refresh_repo.revoke.assert_called_once()


@pytest.mark.asyncio
async def test_logout_unknown_token_no_op(mock_session: AsyncMock) -> None:
    mock_refresh_repo = AsyncMock()
    mock_refresh_repo.get_by_token_hash = AsyncMock(return_value=None)
    with patch("app.services.auth_service.RefreshTokenRepository", return_value=mock_refresh_repo):
        await logout(mock_session, "unknown-token")
    mock_refresh_repo.revoke.assert_not_called()


@pytest.mark.asyncio
async def test_change_password_success(mock_session: AsyncMock) -> None:
    user = _make_user(user_id=uuid.uuid4(), email="u@x.com")
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_id = AsyncMock(return_value=user)
    mock_user_repo.update = AsyncMock()
    mock_refresh_repo = AsyncMock()
    mock_refresh_repo.revoke_all_for_user = AsyncMock(return_value=2)
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.RefreshTokenRepository", return_value=mock_refresh_repo),
        patch("app.services.auth_service.log_auth_event", new_callable=AsyncMock),
        patch("app.services.auth_service.verify_password", return_value=True),
        patch("app.services.auth_service.hash_password", return_value="new_hashed"),
    ):
        await change_password(mock_session, user.user_id, "OldPass1!", "NewPass2!")
    mock_user_repo.update.assert_called_once()
    mock_refresh_repo.revoke_all_for_user.assert_called_once_with(user.user_id)


@pytest.mark.asyncio
async def test_change_password_wrong_current_raises(mock_session: AsyncMock) -> None:
    user = _make_user(user_id=uuid.uuid4(), email="u@x.com")
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_id = AsyncMock(return_value=user)
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.verify_password", return_value=False),
    ):
        with pytest.raises(ChangePasswordError) as exc_info:
            await change_password(mock_session, user.user_id, "WrongPass1!", "NewPass2!")
    assert exc_info.value.http_status == 401


@pytest.mark.asyncio
async def test_change_password_weak_new_raises_400(mock_session: AsyncMock) -> None:
    user = _make_user(user_id=uuid.uuid4(), email="u@x.com")
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_id = AsyncMock(return_value=user)
    with (
        patch("app.services.auth_service.UserRepository", return_value=mock_user_repo),
        patch("app.services.auth_service.verify_password", return_value=True),
    ):
        with pytest.raises(ChangePasswordError) as exc_info:
            await change_password(mock_session, user.user_id, "Pass1!", "short")
    assert exc_info.value.http_status == 400
    assert exc_info.value.error_code == "VALIDATION_ERROR"
