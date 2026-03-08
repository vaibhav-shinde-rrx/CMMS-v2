"""Auth request/response schemas. No password or hash in responses."""

import uuid
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Login body: email and password."""

    email: EmailStr
    password: str = Field(..., min_length=1)


class RefreshRequest(BaseModel):
    """Refresh token body."""

    refresh_token: str = Field(..., min_length=1)


class LogoutRequest(BaseModel):
    """Logout body: refresh token to revoke."""

    refresh_token: str = Field(..., min_length=1)


class ChangePasswordRequest(BaseModel):
    """Change password body. Requires current and new password."""

    currentPassword: str = Field(..., min_length=1)
    newPassword: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    """Login and refresh success: access token and optional refresh token."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Access token TTL in seconds")
    refresh_token: Optional[str] = None


class CurrentUserResponse(BaseModel):
    """GET /users/me: current user profile and permission keys."""

    user_id: uuid.UUID
    email: str
    first_name: str
    last_name: Optional[str] = None
    tenant_id: uuid.UUID
    is_system_user: bool
    permissions: list[str] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    """Structured error for 401/403 (errorCode, message). No secrets."""

    errorCode: str
    message: str
