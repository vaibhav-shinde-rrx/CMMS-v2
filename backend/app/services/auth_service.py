"""Auth service: login, refresh, logout, change_password. Uses security, permissions, audit, repos."""

import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.permissions import resolve_permissions_for_user_in_tenant, user_has_tenant_access
from app.core.security import (
    create_access_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.db.repositories.refresh_token import RefreshTokenRepository
from app.db.repositories.tenant import TenantRepository
from app.db.repositories.tenant_user import TenantUserRepository
from app.db.repositories.user import UserRepository
from app.models.enums import ActionType
from app.schemas.auth import TokenResponse
from app.services.audit_service import log_auth_event


# Sentinel UUID for audit when user is unknown (e.g. login failed, email not found)
_UNKNOWN_USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000000")


def _now_utc() -> datetime:
    """Timezone-aware UTC (for in-memory comparisons)."""
    return datetime.now(timezone.utc)


def _now_utc_naive() -> datetime:
    """Naive UTC for DB columns (TIMESTAMP WITHOUT TIME ZONE). Avoids asyncpg naive/aware mismatch."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _is_locked(user: "User") -> bool:
    """True if user is locked: is_locked and lockout_until in the future."""
    if not user.is_locked or not user.lockout_until:
        return False
    # If lockout_until is naive, treat as UTC
    until = user.lockout_until
    if until.tzinfo is None:
        until = until.replace(tzinfo=timezone.utc)
    return until > _now_utc()


def _clear_lockout(user: "User") -> None:
    """Clear lockout fields (call after successful login)."""
    user.failed_login_attempts = 0
    user.is_locked = False
    user.lockout_until = None


def _apply_lockout(user: "User") -> None:
    """Set lockout after threshold failed attempts."""
    settings = get_settings()
    user.is_locked = True
    user.lockout_until = _now_utc_naive() + timedelta(minutes=settings.lockout_duration_minutes)


async def _primary_tenant_id(
    session: AsyncSession,
    user_id: uuid.UUID,
    tenant_user_repo: TenantUserRepository,
    tenant_repo: TenantRepository,
) -> uuid.UUID | None:
    """First active tenant for user (active tenant_users + active tenant)."""
    tenant_users = await tenant_user_repo.list_by_user(user_id)
    for tu in tenant_users:
        if not tu.is_active:
            continue
        tenant = await tenant_repo.get_by_id(tu.tenant_id)
        if tenant and tenant.is_active:
            return tenant.tenant_id
    return None


class LoginError(Exception):
    """Login failed; attribute error_code and optional http_status (401 vs 403)."""

    def __init__(self, message: str, error_code: str = "AUTH_INVALID_CREDENTIALS", http_status: int = 401):
        self.message = message
        self.error_code = error_code
        self.http_status = http_status
        super().__init__(message)


async def login(
    session: AsyncSession,
    email: str,
    password: str,
) -> TokenResponse:
    """
    Authenticate user by email and password. On success return TokenResponse; on failure raise LoginError.
    Writes USER_LOGIN or USER_LOGIN_FAILED audit; never logs or returns credentials.
    """
    from app.models.user import User

    settings = get_settings()
    user_repo = UserRepository(session)
    tenant_user_repo = TenantUserRepository(session)
    tenant_repo = TenantRepository(session)
    refresh_repo = RefreshTokenRepository(session)

    user: User | None = await user_repo.get_by_email(email)

    if user is None:
        await log_auth_event(
            session,
            ActionType.USER_LOGIN_FAILED,
            entity_id=_UNKNOWN_USER_ID,
            changed_by=_UNKNOWN_USER_ID,
            new_value={"email_attempted": email},
        )
        raise LoginError("Invalid email or password.")

    if not user.is_active:
        await log_auth_event(
            session,
            ActionType.USER_LOGIN_FAILED,
            entity_id=user.user_id,
            changed_by=user.user_id,
            new_value={"reason": "inactive_user"},
        )
        raise LoginError("Invalid email or password.")

    if _is_locked(user):
        await log_auth_event(
            session,
            ActionType.USER_LOGIN_FAILED,
            entity_id=user.user_id,
            changed_by=user.user_id,
            new_value={"reason": "locked"},
        )
        raise LoginError("Invalid email or password.")

    if not verify_password(password, user.password_hash):
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        if user.failed_login_attempts >= settings.lockout_failed_attempts:
            _apply_lockout(user)
        await user_repo.update(user)
        await log_auth_event(
            session,
            ActionType.USER_LOGIN_FAILED,
            entity_id=user.user_id,
            changed_by=user.user_id,
            new_value={"reason": "invalid_password"},
        )
        raise LoginError("Invalid email or password.")

    primary_tenant_id = await _primary_tenant_id(session, user.user_id, tenant_user_repo, tenant_repo)
    if primary_tenant_id is None:
        await log_auth_event(
            session,
            ActionType.USER_LOGIN_FAILED,
            entity_id=user.user_id,
            changed_by=user.user_id,
            new_value={"reason": "no_active_tenant"},
        )
        raise LoginError(
            "User has no active tenant.",
            error_code="AUTH_FORBIDDEN",
            http_status=403,
        )

    _clear_lockout(user)
    user.last_login_at = _now_utc_naive()
    await user_repo.update(user)

    permissions = await resolve_permissions_for_user_in_tenant(session, user.user_id, primary_tenant_id)

    access_token = create_access_token(
        user_id=user.user_id,
        email=user.email,
        tenant_id=primary_tenant_id,
        is_system_user=user.is_system_user,
        permissions=permissions,
    )

    refresh_plain = secrets.token_urlsafe(32)
    refresh_hash = hash_refresh_token(refresh_plain)
    expires_at = _now_utc_naive() + timedelta(days=settings.jwt_refresh_expires_days)
    await refresh_repo.create(refresh_hash, user.user_id, expires_at)

    await log_auth_event(
        session,
        ActionType.USER_LOGIN,
        entity_id=user.user_id,
        changed_by=user.user_id,
        tenant_id=primary_tenant_id,
        new_value={"tenant_id": str(primary_tenant_id)},
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.jwt_access_expires_seconds,
        refresh_token=refresh_plain,
    )


async def refresh(
    session: AsyncSession,
    refresh_token_plain: str,
) -> TokenResponse:
    """
    Exchange a valid refresh token for new access and refresh tokens; old token is revoked (rotation).
    Raises LoginError with AUTH_REFRESH_INVALID on invalid/expired/revoked token.
    """
    from app.models.user import User

    settings = get_settings()
    refresh_repo = RefreshTokenRepository(session)
    user_repo = UserRepository(session)
    tenant_user_repo = TenantUserRepository(session)
    tenant_repo = TenantRepository(session)

    token_hash = hash_refresh_token(refresh_token_plain)
    row = await refresh_repo.get_by_token_hash(token_hash)
    if row is None:
        raise LoginError("Refresh token invalid or expired.", error_code="AUTH_REFRESH_INVALID")
    if row.is_revoked:
        raise LoginError("Refresh token invalid or expired.", error_code="AUTH_REFRESH_INVALID")
    if row.expires_at.tzinfo is None:
        exp = row.expires_at.replace(tzinfo=timezone.utc)
    else:
        exp = row.expires_at
    if exp <= _now_utc():
        raise LoginError("Refresh token invalid or expired.", error_code="AUTH_REFRESH_INVALID")

    user: User | None = await user_repo.get_by_id(row.user_id)
    if user is None or not user.is_active:
        await refresh_repo.revoke(row)
        raise LoginError("Refresh token invalid or expired.", error_code="AUTH_REFRESH_INVALID")

    primary_tenant_id = await _primary_tenant_id(session, user.user_id, tenant_user_repo, tenant_repo)
    if primary_tenant_id is None:
        await refresh_repo.revoke(row)
        raise LoginError("User has no active tenant.", error_code="AUTH_REFRESH_INVALID")

    await refresh_repo.revoke(row)

    permissions = await resolve_permissions_for_user_in_tenant(session, user.user_id, primary_tenant_id)
    access_token = create_access_token(
        user_id=user.user_id,
        email=user.email,
        tenant_id=primary_tenant_id,
        is_system_user=user.is_system_user,
        permissions=permissions,
    )
    new_refresh_plain = secrets.token_urlsafe(32)
    new_refresh_hash = hash_refresh_token(new_refresh_plain)
    expires_at = _now_utc_naive() + timedelta(days=settings.jwt_refresh_expires_days)
    await refresh_repo.create(new_refresh_hash, user.user_id, expires_at)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.jwt_access_expires_seconds,
        refresh_token=new_refresh_plain,
    )


async def logout(
    session: AsyncSession,
    refresh_token_plain: str,
) -> None:
    """Revoke the given refresh token and write USER_LOGOUT audit. Idempotent for unknown token."""
    refresh_repo = RefreshTokenRepository(session)
    token_hash = hash_refresh_token(refresh_token_plain)
    row = await refresh_repo.get_by_token_hash(token_hash)
    if row is None:
        return
    if row.is_revoked:
        return
    await refresh_repo.revoke(row)
    await log_auth_event(
        session,
        ActionType.USER_LOGOUT,
        entity_id=row.user_id,
        changed_by=row.user_id,
    )


def _validate_new_password_complexity(new_password: str) -> str | None:
    """Return None if valid; else error message. FRD §5.0.5: min 8, 1 upper, 1 lower, 1 digit, 1 special."""
    if len(new_password) < 8:
        return "Password must be at least 8 characters."
    if not any(c.isupper() for c in new_password):
        return "Password must contain at least one uppercase letter."
    if not any(c.islower() for c in new_password):
        return "Password must contain at least one lowercase letter."
    if not any(c.isdigit() for c in new_password):
        return "Password must contain at least one digit."
    special = "!@#$%^&*()_+-=[]{}|;:',.<>?/`~"
    if not any(c in special for c in new_password):
        return "Password must contain at least one special character."
    return None


class ChangePasswordError(Exception):
    def __init__(self, message: str, error_code: str = "VALIDATION_ERROR", http_status: int = 400):
        self.message = message
        self.error_code = error_code
        self.http_status = http_status
        super().__init__(message)


async def change_password(
    session: AsyncSession,
    user_id: uuid.UUID,
    current_password: str,
    new_password: str,
) -> None:
    """
    Update password for user; revoke all refresh tokens; write USER_PASSWORD_CHANGE audit.
    Raises ChangePasswordError for wrong current or complexity failure; never includes password in audit.
    """
    from app.models.user import User

    user_repo = UserRepository(session)
    refresh_repo = RefreshTokenRepository(session)

    user: User | None = await user_repo.get_by_id(user_id)
    if user is None:
        raise ChangePasswordError("User not found.", error_code="AUTH_TOKEN_INVALID", http_status=401)
    if not verify_password(current_password, user.password_hash):
        raise ChangePasswordError(
            "Current password is incorrect.",
            error_code="AUTH_INVALID_CREDENTIALS",
            http_status=401,
        )
    err = _validate_new_password_complexity(new_password)
    if err:
        raise ChangePasswordError(err, error_code="VALIDATION_ERROR", http_status=400)

    user.password_hash = hash_password(new_password)
    user.password_updated_at = _now_utc_naive()
    await user_repo.update(user)
    await refresh_repo.revoke_all_for_user(user_id)

    await log_auth_event(
        session,
        ActionType.USER_PASSWORD_CHANGE,
        entity_id=user_id,
        changed_by=user_id,
        new_value={"password_changed": True},
    )
