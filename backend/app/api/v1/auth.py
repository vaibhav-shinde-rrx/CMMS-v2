"""Auth routes: login, refresh, logout, change-password. No password or hash in response or logs."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, get_current_user
from app.db.session import get_session
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    TokenResponse,
)
from app.services.auth_service import (
    ChangePasswordError,
    LoginError,
    change_password,
    login,
    logout,
    refresh,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def auth_login(
    body: LoginRequest,
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    """Authenticate with email and password; return access and refresh tokens."""
    try:
        return await login(session, body.email, body.password)
    except LoginError as e:
        raise HTTPException(status_code=e.http_status, detail={"errorCode": e.error_code, "message": e.message})


@router.post("/refresh", response_model=TokenResponse)
async def auth_refresh(
    body: RefreshRequest,
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    """Exchange refresh token for new access and refresh tokens (rotation)."""
    try:
        return await refresh(session, body.refresh_token)
    except LoginError as e:
        raise HTTPException(status_code=e.http_status, detail={"errorCode": e.error_code, "message": e.message})


@router.post("/logout", status_code=204)
async def auth_logout(
    body: LogoutRequest,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Revoke the given refresh token."""
    await logout(session, body.refresh_token)


@router.post("/change-password", status_code=204)
async def auth_change_password(
    body: ChangePasswordRequest,
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    """Change authenticated user's password; invalidates all refresh tokens."""
    try:
        await change_password(session, current_user.user_id, body.currentPassword, body.newPassword)
    except ChangePasswordError as e:
        raise HTTPException(status_code=e.http_status, detail={"errorCode": e.error_code, "message": e.message})
