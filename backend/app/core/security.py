"""Password hashing, JWT create/validate, and refresh token hashing. Never log or return password/hash."""

import hashlib
import uuid
from datetime import datetime, timezone
from typing import Any

import jwt
from passlib.context import CryptContext

from app.core.config import get_settings

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


_BCRYPT_MAX_BYTES = 72


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password with bcrypt. Never log the input or output.
    Plaintext must be at most 72 bytes UTF-8 (bcrypt limit); raises ValueError if longer.
    """
    encoded = plain_password.encode("utf-8")
    if len(encoded) > _BCRYPT_MAX_BYTES:
        raise ValueError("Password must be at most 72 bytes (UTF-8)")
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed: str | None) -> bool:
    """Verify a plaintext password against a bcrypt hash. Returns False if hash is None.
    Plaintext must be at most 72 bytes UTF-8; raises ValueError if longer.
    """
    if hashed is None:
        return False
    encoded = plain_password.encode("utf-8")
    if len(encoded) > _BCRYPT_MAX_BYTES:
        raise ValueError("Password must be at most 72 bytes (UTF-8)")
    return _pwd_context.verify(plain_password, hashed)


def hash_refresh_token(token: str) -> str:
    """Return SHA-256 hex digest of the refresh token. Used for storage and lookup."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


# --- JWT claims (per FRD §5.0.8) ---
# sub: user_id, email, tenant_id, is_system_user, permissions, exp, iat, optional iss, aud


def create_access_token(
    *,
    user_id: uuid.UUID,
    email: str,
    tenant_id: uuid.UUID,
    is_system_user: bool,
    permissions: list[str],
    expires_delta_seconds: int | None = None,
) -> str:
    """Encode a JWT access token with standard claims. Uses settings for secret and expiry."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    exp_seconds = expires_delta_seconds or settings.jwt_access_expires_seconds
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "email": email,
        "tenant_id": str(tenant_id),
        "is_system_user": is_system_user,
        "permissions": permissions,
        "exp": now.timestamp() + exp_seconds,
        "iat": now.timestamp(),
    }
    if settings.jwt_issuer:
        payload["iss"] = settings.jwt_issuer
    if settings.jwt_audience:
        payload["aud"] = settings.jwt_audience
    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict[str, Any] | None:
    """
    Decode and validate JWT (signature and exp). Returns payload dict or None if invalid/expired.
    Does not log token or payload.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
        )
        return payload
    except jwt.InvalidTokenError:
        return None
