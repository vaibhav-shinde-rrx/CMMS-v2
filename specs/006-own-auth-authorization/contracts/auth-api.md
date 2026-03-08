# Contract: Auth and Current User API (006)

**Feature**: 006-own-auth-authorization  
**Base path**: `/api/v1`  
**Spec**: [spec.md](../spec.md), FRD §5.0

## Overview

- **Login**: POST /api/v1/auth/login (email + password → access_token, optional refresh_token).
- **Refresh**: POST /api/v1/auth/refresh (refresh_token → new access_token, new refresh_token; rotation).
- **Logout**: POST /api/v1/auth/logout (refresh_token → revoke; 204).
- **Change password**: POST /api/v1/auth/change-password (currentPassword, newPassword; invalidates all refresh tokens for user).
- **Current user**: GET /api/v1/users/me (Bearer token → user + permission keys).

All auth endpoints use structured error responses (errorCode, message). No password or hash in any response or log.

---

## POST /api/v1/auth/login

**Purpose**: Authenticate with email and password; return tokens and update last login.

| Aspect | Requirement |
|--------|-------------|
| Method | POST |
| Path | `/api/v1/auth/login` |
| Request body | JSON: `email` (string, required), `password` (string, required) |
| Success | 200 OK |
| Success body | `access_token` (string), `token_type` ("bearer"), `expires_in` (integer, seconds), optional `refresh_token` (string) |
| Validation | Email format; password non-empty. User must exist, IsActive=true, not locked (LockoutUntil in past or null). User must have at least one active tenant. |
| Error (invalid credentials / inactive / locked) | 401 Unauthorized; body e.g. `{"errorCode": "AUTH_INVALID_CREDENTIALS", "message": "Invalid email or password."}` — generic message, no distinction. |
| Error (active user but inactive tenant) | 403 Forbidden; structured body. |
| Side effects | On success: update users.last_login_at; reset users.failed_login_attempts (and clear is_locked/lockout_until). Audit: USER_LOGIN. On failure: increment failed_login_attempts; if reach N (e.g. 5) set is_locked, lockout_until=now+M min. Audit: USER_LOGIN_FAILED (no credentials in payload). |

**Example request**

```http
POST /api/v1/auth/login HTTP/1.1
Content-Type: application/json

{"email": "user@example.com", "password": "SecurePass1!"}
```

**Example response (200)**

```json
{
  "access_token": "eyJhbGc...",
  "refresh_token": "opaque-string-or-jwt",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## POST /api/v1/auth/refresh

**Purpose**: Issue new access token (and new refresh token) using valid refresh token; rotate (invalidate old).

| Aspect | Requirement |
|--------|-------------|
| Method | POST |
| Path | `/api/v1/auth/refresh` |
| Request body | JSON: `refresh_token` (string, required) |
| Success | 200 OK; same shape as login (access_token, token_type, expires_in, optional refresh_token) |
| Error (expired / revoked / invalid) | 401 Unauthorized; structured body (e.g. errorCode AUTH_REFRESH_INVALID) |
| Side effects | Lookup by SHA-256 hash of refresh_token; set IsRevoked=true, RevokedAt=now on old row; insert new refresh_tokens row for new token. No audit required for refresh (optional per product). |

---

## POST /api/v1/auth/logout

**Purpose**: Revoke the given refresh token.

| Aspect | Requirement |
|--------|-------------|
| Method | POST |
| Path | `/api/v1/auth/logout` |
| Request body | JSON: `refresh_token` (string, required) |
| Success | 204 No Content |
| Error | 401 if token invalid/expired/revoked (optional; some implementations return 204 even for unknown token to avoid leaking validity). Spec: revoke in REFRESH_TOKENS; 204. |
| Side effects | Find by token_hash; set IsRevoked=true, RevokedAt=now. Audit: USER_LOGOUT (EntityName USER, EntityId = user_id). |

---

## POST /api/v1/auth/change-password

**Purpose**: Change authenticated user's password; invalidate all refresh tokens for that user.

| Aspect | Requirement |
|--------|-------------|
| Method | POST |
| Path | `/api/v1/auth/change-password` |
| Auth | Bearer token required |
| Request body | JSON: `currentPassword` (string), `newPassword` (string) |
| Success | 200 OK or 204 No Content (implementation choice) |
| Validation | currentPassword must match stored hash. newPassword must meet complexity (min 8 chars; 1 upper, 1 lower, 1 digit, 1 special). |
| Error (wrong current password) | 401 Unauthorized; structured body |
| Error (new password does not meet complexity) | 400 Bad Request; structured body |
| Side effects | Update users.password_hash, users.password_updated_at. Revoke all refresh_tokens for user (IsRevoked=true, RevokedAt=now). Audit: USER_PASSWORD_CHANGE; OldValue/NewValue must NOT contain password or hash. |

---

## GET /api/v1/users/me

**Purpose**: Return current authenticated user and effective permission keys (for frontend).

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/users/me` |
| Auth | Bearer token required |
| Success | 200 OK |
| Response body | User profile (e.g. user_id, email, first_name, last_name, tenant_id, is_system_user) and list of permission keys (e.g. `permissions`: ["TENANT_VIEW", "USER_VIEW"]). Shape suitable for frontend. |
| Error (missing/invalid/expired token) | 401 Unauthorized; structured body |
| Error (token valid but no permission for this endpoint if gated) | 403 Forbidden; structured body. Spec: GET /users/me may require only valid token (no extra permission key). |

**Example response (200)**

```json
{
  "user_id": "uuid",
  "email": "user@example.com",
  "first_name": "Jane",
  "last_name": "Doe",
  "tenant_id": "uuid",
  "is_system_user": false,
  "permissions": ["TENANT_VIEW", "USER_VIEW", "USER_CREATE"]
}
```

---

## Structured Error Response

For 401/403 (and 400 validation), use a consistent shape so clients can parse:

```json
{
  "errorCode": "AUTH_INVALID_CREDENTIALS",
  "message": "Invalid email or password."
}
```

**Suggested errorCode values**

| Code | HTTP | When |
|------|------|------|
| AUTH_INVALID_CREDENTIALS | 401 | Login: bad email/password, inactive user, or locked (generic message) |
| AUTH_TOKEN_INVALID | 401 | Missing, malformed, or expired Bearer token |
| AUTH_REFRESH_INVALID | 401 | Refresh: token expired, revoked, or unknown |
| AUTH_FORBIDDEN | 403 | Valid token but insufficient permission (require_permission) or inactive tenant on login |
| VALIDATION_ERROR | 400 | e.g. newPassword does not meet complexity |

Logs and responses must never contain password or hash.

---

## Protected Routes and Dependencies

- **get_current_user**: Dependency that extracts Bearer token, validates JWT (signature, exp, iss/aud if configured), builds CurrentUser from claims. Raises 401 if missing/invalid/expired.
- **require_permission(permission_key)**: Dependency that depends on get_current_user and checks permission_key in current user's permissions; raises 403 if not present.

All protected routes (including GET /users/me and POST /auth/change-password) use get_current_user. Routes that enforce a specific permission use require_permission("PERMISSION_KEY").
