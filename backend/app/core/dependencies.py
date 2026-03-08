"""FastAPI dependencies: get_current_user (JWT), require_permission. 401/403 with structured error body."""

import uuid
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_access_token

_security = HTTPBearer(auto_error=False)


class CurrentUser:
    """Authenticated user from JWT claims. Injected via get_current_user."""

    def __init__(
        self,
        user_id: uuid.UUID,
        email: str,
        tenant_id: uuid.UUID,
        is_system_user: bool,
        permissions: list[str],
    ):
        self.user_id = user_id
        self.email = email
        self.tenant_id = tenant_id
        self.is_system_user = is_system_user
        self.permissions = permissions


def _error_401_token() -> None:
    raise HTTPException(
        status_code=401,
        detail={"errorCode": "AUTH_TOKEN_INVALID", "message": "Invalid or expired token."},
    )


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_security)],
) -> CurrentUser:
    """
    Extract Bearer token from Authorization header, validate JWT, return CurrentUser.
    Raises 401 with structured body (errorCode, message) if missing, invalid, or expired.
    """
    if credentials is None:
        _error_401_token()
    token = credentials.credentials
    payload = decode_access_token(token)
    if payload is None:
        _error_401_token()
    try:
        user_id = uuid.UUID(payload["sub"])
        tenant_id = uuid.UUID(payload["tenant_id"])
        email = str(payload.get("email", ""))
        is_system_user = bool(payload.get("is_system_user", False))
        perms = payload.get("permissions")
        if not isinstance(perms, list):
            perms = []
        permissions = [str(p) for p in perms]
    except (KeyError, ValueError, TypeError):
        _error_401_token()
    return CurrentUser(
        user_id=user_id,
        email=email,
        tenant_id=tenant_id,
        is_system_user=is_system_user,
        permissions=permissions,
    )


def require_permission(permission_key: str):
    """
    Dependency that requires get_current_user and checks permission_key in current user's permissions.
    Raises 403 with errorCode AUTH_FORBIDDEN if permission not present.
    """

    async def _require(current_user: Annotated[CurrentUser, Depends(get_current_user)]) -> CurrentUser:
        if permission_key not in current_user.permissions:
            raise HTTPException(
                status_code=403,
                detail={"errorCode": "AUTH_FORBIDDEN", "message": "Insufficient permission."},
            )
        return current_user

    return Depends(_require)
