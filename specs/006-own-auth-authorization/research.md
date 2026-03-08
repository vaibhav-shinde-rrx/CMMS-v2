# Research: Own Authentication and Authorization (006)

**Feature**: 006-own-auth-authorization  
**Date**: 2026-03-08

## 1. JWT Library and Token Shape

**Decision**: Use **PyJWT** for encoding and decoding access tokens (per constitution Stack & Deployment Reference and Principle VIII).

**Rationale**: Constitution mandates PyJWT; it is stable, widely used, and supports RS256/HS256 and standard claims (sub, exp, iat, iss, aud). No need to evaluate alternatives.

**Alternatives considered**: None; constitution is binding.

---

## 2. Password Hashing

**Decision**: Use **bcrypt** via **passlib** (e.g. `passlib[bcrypt]`).

**Rationale**: FRD §5.0.5 specifies bcrypt or Argon2; constitution Stack Reference specifies bcrypt. Passlib provides a consistent API and handles salt generation; compatible with existing PasswordHash column (store bcrypt hash string). No plaintext or salt stored separately for bcrypt (salt embedded in hash).

**Alternatives considered**: Argon2 — equally acceptable per FRD but constitution explicitly names bcrypt; using bcrypt for alignment.

---

## 3. Permission Resolution: Embed in Token vs Resolve on Request

**Decision**: **Embed effective permission keys in the JWT** at login (and refresh) so that protected routes do not need to hit the DB for permission resolution on every request. Primary tenant, user_id, email, is_system_user also in claims.

**Rationale**: Spec allows “permissions (or allow resolution from claims)”; embedding avoids N+1 permission lookups per request and keeps token self-contained. Permission set is computed once at login/refresh via the chain User → TENANT_USERS → USER_GROUP_USERS → GROUP_ROLES → ROLES → MODULE_PERMISSIONS (PermissionKey). If token is used beyond expiry, no stale permission escalation beyond token lifetime. Revocation of roles/permissions takes effect on next login or refresh.

**Alternatives considered**: Resolve on every request — correct but higher DB load and latency; rejected for performance and simplicity. Hybrid (embed but re-check for sensitive ops) — can be added later if needed; not in scope for this feature.

---

## 4. Failed Login Audit ActionType

**Decision**: Add **USER_LOGIN_FAILED** to the canonical ActionType enum and use it for audit entries when a login attempt fails (invalid credentials, locked, inactive user, inactive tenant). LDM document lists USER_LOGIN, USER_LOGOUT, USER_PASSWORD_CHANGE; FRD §5.0.7 requires “Failed login attempt” to be logged. Extending the LDM convention with USER_LOGIN_FAILED keeps audit queryable and consistent.

**Rationale**: Spec FR-003 requires recording failed login attempts without credentials; a distinct ActionType supports forensics and reporting. No password or hash in OldValue/NewValue; EntityName USER, EntityId = user_id when user can be identified (e.g. by email lookup), or leave EntityId null if we do not want to reveal that the email existed.

**Alternatives considered**: Reuse USER_LOGIN with a “success: false” flag in NewValue — possible but less query-friendly. Omit ActionType for failures — contradicts spec. **Chosen**: USER_LOGIN_FAILED; document in data-model and contracts.

---

## 5. Refresh Token Storage and Rotation

**Decision**: Store **SHA-256 hash** of the refresh token in REFRESH_TOKENS.TokenHash (per LDM and FRD §5.0.11). On refresh: lookup by hash, validate not expired and not revoked, then **rotate**: set IsRevoked=True and RevokedAt=now on the old row, insert new row with new token hash and new ExpiresAt. Return new access token and new refresh token to client.

**Rationale**: LDM and existing RefreshToken model already define TokenHash; FRD requires rotation (invalidate old, issue new). SHA-256 is one-way; plaintext token never stored. Rotation limits impact of token leakage.

**Alternatives considered**: Store opaque token ID only — would require storing token secret elsewhere; hash is standard. No rotation — FRD mandates rotation; rejected.

---

## 6. Primary Tenant for JWT

**Decision**: **Primary tenant** = first active tenant association for the user (TENANT_USERS where UserId and IsActive=true, joined to Tenants where IsActive=true), ordered by a deterministic rule (e.g. TenantId ASC or CreatedAt ASC). Expose as `tenant_id` claim. If user has no active tenant, login fails (403) per spec.

**Rationale**: Spec and FRD require tenant_id (primary tenant) in token. “First” active tenant is a simple, deterministic rule; product may refine later (e.g. “last used tenant” stored in preferences).

**Alternatives considered**: Random active tenant — non-deterministic, confusing. Require client to pass tenant — adds complexity; not in FRD for login.

---

## 7. Configuration (JWT and Lockout)

**Decision**: **Config via environment** (Pydantic BaseSettings in `core/config.py`): `JWT_SECRET_KEY` (required), `JWT_ALGORITHM` (default HS256), `JWT_ACCESS_EXPIRES_SECONDS` (e.g. 3600), `JWT_REFRESH_EXPIRES_DAYS` (e.g. 7), `JWT_ISSUER` (optional), `JWT_AUDIENCE` (optional). Lockout: `LOCKOUT_FAILED_ATTEMPTS` (default 5), `LOCKOUT_DURATION_MINUTES` (default 15). Validation at startup.

**Rationale**: Constitution: secrets and config from environment; no secrets in repo. Overridable for tests (e.g. short expiry, small lockout window).

**Alternatives considered**: Hardcoded defaults only — rejected; env allows deployment flexibility.

---

## 8. Error Response Shape

**Decision**: Structured error body for 401/403: `{"detail": [{"type": "...", "loc": [], "msg": "..."}]}` (FastAPI default) or a single object `{"errorCode": "AUTH_INVALID_CREDENTIALS", "message": "Invalid email or password."}` per FRD §5.0.8. Use **consistent schema** (e.g. `errorCode`, `message`) for auth endpoints so clients can parse reliably.

**Rationale**: FRD specifies errorCode + message for auth errors; spec requires structured 401/403 and no secrets in responses. Align with FRD wording for “Invalid email or password” (generic).

**Alternatives considered**: Plain FastAPI HTTPException — can be customized to return errorCode/message; chosen for contract clarity.
