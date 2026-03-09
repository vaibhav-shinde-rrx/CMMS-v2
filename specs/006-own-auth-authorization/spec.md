# Feature Specification: Own Authentication and Authorization for CMMS User Management

**Feature Branch**: `006-own-auth-authorization`  
**Created**: 2026-03-08  
**Status**: Draft  
**Input**: User description: "am implementing our own authentication and authorization for the CMMS User Management module"

## Clarifications

### Session 2026-03-08

- Q: Should User Story 7 (Optional user registration) be in scope? → A: No; deferred and excluded from scope. Registration will not be built in this feature; users are created via admin or other flows (e.g. future User Management APIs).
- Q: What performance target should apply to login and token refresh? → A: Add numeric target: p95 response time ≤ 2 seconds for login and refresh under normal load.
- Q: Should failed login attempts be recorded in the audit log? → A: Always record failed login attempts (no credentials) in the audit log.
- Q: On password change, should existing refresh tokens be invalidated? → A: Always invalidate all existing refresh tokens for the user on password change (force re-login everywhere).
- Q: When lockout period has expired, how is the account unlocked? → A: When LockoutUntil is in the past, account is unlocked immediately; next login attempt (success or fail) is evaluated normally; successful login resets failed-attempt count.
- Q: Is global or per-IP rate limiting for auth endpoints in scope? → A: No; per-account lockout only. Global/per-IP rate limiting is out of scope for this feature and may be added later via infrastructure.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Sign in with email and password (Priority: P1)

A user signs in by providing email and password. The system validates credentials against stored user data, enforces account status and lockout rules, and on success returns an access token (and optionally a refresh token). The system updates last-login time and records an audit entry for success; failed attempts are always recorded in the audit log without exposing credentials. Passwords and hashes are never logged or returned.

**Why this priority**: Login is the entry point for all authenticated use of the system.

**Independent Test**: User can complete sign-in with valid credentials and receive a token; user with invalid credentials or locked/inactive account receives a safe, generic error without information leakage.

**Acceptance Scenarios**:

1. **Given** valid email and password for an active user in an active tenant, **When** the user submits credentials, **Then** the system returns an access token (and optionally refresh token), updates last-login time, and writes an audit entry for successful login.
2. **Given** invalid email or password, **When** the user submits credentials, **Then** the system returns a generic error (e.g. invalid credentials) and does not reveal whether the email or password was wrong; records a failed attempt for lockout and writes an audit entry (no credentials).
3. **Given** a user that is inactive or locked (per lockout rules), **When** the user submits credentials, **Then** the system returns an error (e.g. 401) with a generic message and does not issue a token.
4. **Given** a user whose primary tenant is inactive, **When** the user submits valid credentials, **Then** the system rejects the request (e.g. 403) and does not issue a token.

---

### User Story 2 - Access protected resources with token (Priority: P1)

An authenticated user sends requests to protected endpoints by including a bearer token. The system validates the token (signature and expiry, and issuer/audience if configured), builds the current user context from token claims (user id, tenant id, system-user flag, permissions). If permissions are not embedded in the token, the system resolves effective permissions per the role model (User → tenant and group membership → group roles → role permissions). Missing, invalid, or expired token results in 401. A dependency-injectable “current user” is used by all protected routes.

**Why this priority**: Authorization is required for every protected operation.

**Independent Test**: Requests with a valid token are accepted and current user and permissions are available; requests without a token or with invalid/expired token receive 401.

**Acceptance Scenarios**:

1. **Given** a valid bearer token with required claims, **When** the user calls a protected endpoint, **Then** the system accepts the request and provides current user (user id, tenant id, is_system_user, effective permissions).
2. **Given** a missing, invalid, or expired token, **When** the user calls a protected endpoint, **Then** the system returns 401 and does not expose secrets in responses or logs.
3. **Given** a token without permissions embedded, **When** the user calls a protected endpoint, **Then** the system resolves effective permissions via the chain User → TENANT_USERS → USER_GROUP_USERS → GROUP_ROLES → ROLES → MODULE_PERMISSIONS and uses that set for authorization.

---

### User Story 3 - Permission checks and current user profile (Priority: P1)

Protected operations that require a specific permission are gated by a permission check (e.g. require_permission(permission_key)) that depends on the current user. If the permission key is not in the user’s effective permissions, the system returns 403. A dedicated “current user” endpoint returns the authenticated user’s profile and permission keys in a shape suitable for the frontend. Responses for 401 and 403 are structured and do not include secrets in logs.

**Why this priority**: Enables role-based UI and API enforcement.

**Independent Test**: User with required permission can call the operation and get current user profile; user without the permission receives 403.

**Acceptance Scenarios**:

1. **Given** the current user has the required permission key, **When** they call an endpoint protected by that permission, **Then** the request is allowed.
2. **Given** the current user does not have the required permission key, **When** they call an endpoint protected by that permission, **Then** the system returns 403 with a structured response.
3. **Given** an authenticated user, **When** they request their own profile (e.g. “current user” or “me”), **Then** the system returns the user and their effective permission keys in a consistent shape for the frontend.

---

### User Story 4 - Refresh token and logout (Priority: P2)

A user can obtain a new access token (and optionally a new refresh token) by submitting a valid refresh token. The system validates the refresh token (e.g. via stored hash), invalidates the old token (rotation), and issues a new one. Expired or revoked refresh tokens receive 401. On logout, the user submits the refresh token; the system revokes it and returns success (e.g. 204). Logout is audited (e.g. USER_LOGOUT).

**Why this priority**: Session lifecycle and security (rotation, revocation).

**Independent Test**: User can refresh to get new tokens and can logout to revoke the refresh token; reuse of an already-used refresh token fails.

**Acceptance Scenarios**:

1. **Given** a valid, non-revoked, non-expired refresh token, **When** the user requests a token refresh, **Then** the system invalidates the old token, issues new access (and optionally refresh) token, and returns them.
2. **Given** an expired, revoked, or unknown refresh token, **When** the user requests refresh, **Then** the system returns 401.
3. **Given** a valid refresh token, **When** the user requests logout, **Then** the system revokes the token (e.g. in REFRESH_TOKENS), returns success (e.g. 204), and writes an audit entry (e.g. USER_LOGOUT).

---

### User Story 5 - Change password (Priority: P2)

An authenticated user can change their password by submitting current password and new password. The system validates the current password, enforces password complexity rules (length and character mix per policy), updates the stored hash and password-updated timestamp, and writes an audit entry (e.g. USER_PASSWORD_CHANGE). Audit snapshots must not contain password or hash. All existing refresh tokens for the user are invalidated so the user must sign in again on every device.

**Why this priority**: Security and compliance for credential updates.

**Independent Test**: User can change password with correct current password and compliant new password; wrong current password or non-compliant new password is rejected; audit is written without secrets.

**Acceptance Scenarios**:

1. **Given** correct current password and new password meeting complexity rules, **When** the user submits a change-password request, **Then** the system updates the password hash and timestamp and writes an audit entry; OldValue/NewValue in audit do not contain password or hash.
2. **Given** wrong current password, **When** the user submits a change-password request, **Then** the system returns an error (e.g. 401) and does not update the password.
3. **Given** new password that does not meet complexity (length, uppercase, lowercase, number, special character), **When** the user submits a change-password request, **Then** the system returns a validation error and does not update the password.

---

### User Story 6 - Account lockout after failed logins (Priority: P2)

After a defined number of consecutive failed login attempts (e.g. 5), the system locks the account for a defined duration (e.g. 15 minutes). Login requests for a locked account are rejected. On successful login, the system resets the failed-attempt count. Lockout state uses the existing user fields (e.g. FailedLoginAttempts, IsLocked, LockoutUntil) as defined in the data model.

**Why this priority**: Reduces risk of brute-force attacks.

**Independent Test**: After N failed attempts, login is rejected until lockout expires; one successful login resets the counter.

**Acceptance Scenarios**:

1. **Given** fewer than N failed attempts for the account, **When** the user fails login again, **Then** the system increments the failed-attempt count and returns a generic error.
2. **Given** N (e.g. 5) failed attempts have been reached, **When** the next failure occurs or a login is attempted, **Then** the system sets the account as locked (e.g. IsLocked, LockoutUntil) and rejects login with a generic error.
3. **Given** a locked account whose lockout period has not expired, **When** the user attempts login, **Then** the system rejects the request (e.g. 401) without revealing that the account is locked (generic message).
4. **Given** a locked account whose lockout period has expired (LockoutUntil in the past), **When** the user attempts login, **Then** the account is treated as unlocked; the attempt is evaluated normally (valid credentials → success and reset failed-attempt count; invalid → generic error and increment count).
5. **Given** any number of prior failures, **When** the user completes a successful login, **Then** the system resets the failed-attempt count (and clears lock state if applicable).

---

### Out of scope (deferred)

- **User registration**: Public self-service user registration (and any dedicated registration endpoint or USER_CREATE audit from registration) is **excluded** from this feature. Users are created via admin or other flows (e.g. future User Management APIs). No registration API or USER_CREATE audit for self-registration is required.
- **Global/per-IP rate limiting**: Rate limiting beyond per-account lockout (e.g. global or per-IP throttling of login/refresh) is **out of scope** for this feature and may be added later via infrastructure (e.g. API gateway or reverse proxy).

---

### Edge Cases

- Inactive user or inactive tenant: login rejected with generic or appropriate status; no token issued.
- Locked account: login rejected with generic message; no indication that the account is locked.
- Refresh with already-used (rotated) token: 401.
- Token missing required claims (e.g. user id, tenant id): treated as invalid; 401.
- Change password with wrong current password: 401; no update.
- User or tenant deactivated after token issuance: token remains valid until expiry; next login or permission resolution reflects current state.
- Passwords and hashes must never appear in logs, audit OldValue/NewValue, or API responses.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a login capability that accepts email and password, validates against stored user credentials (using a secure hash comparison), and rejects login when the user is inactive or locked (per lockout rules).
- **FR-002**: On successful login, system MUST issue an access token containing at least: subject (user id), email, primary tenant id, is_system_user flag, effective permissions (or allow resolution from claims), and expiry/issued-at (and issuer/audience if configured). System MUST return access token, token type (e.g. Bearer), and expires_in; optionally return a refresh token. System MUST update last-login time and MUST NOT log or return password or hash.
- **FR-003**: System MUST record an audit entry for successful login (canonical action e.g. USER_LOGIN) and MUST record failed login attempts without storing credentials (canonical action per LDM, e.g. USER_LOGIN_FAILED).
- **FR-004**: For protected requests, system MUST extract and validate the bearer token (signature and expiry; issuer/audience if configured), build current user from claims (user id, tenant id, is_system_user, permissions). If permissions are not in the token, system MUST resolve effective permissions per the role model (User → TENANT_USERS → USER_GROUP_USERS → GROUP_ROLES → ROLES → MODULE_PERMISSIONS). Missing, invalid, or expired token MUST result in 401. Current user MUST be dependency-injectable for use by all protected routes.
- **FR-005**: System MUST support a permission gate (e.g. require_permission(permission_key)) that depends on current user and returns 403 when the permission key is not in the user’s effective permissions.
- **FR-006**: System MUST provide a “current user” or “me” endpoint that returns the authenticated user and their effective permission keys in a shape suitable for the frontend. Responses for 401 and 403 MUST be structured; no secrets in logs.
- **FR-007**: System MUST provide a refresh endpoint that accepts a refresh token, validates it (e.g. via stored hash such as SHA-256 of token), rotates the token (invalidate old, issue new) per policy, and returns 401 if the token is expired or revoked.
- **FR-008**: System MUST provide a logout endpoint that accepts a refresh token, revokes it in the token store, returns success (e.g. 204), and records an audit entry (e.g. USER_LOGOUT).
- **FR-009**: System MUST provide a change-password endpoint that accepts current password and new password, validates current password, enforces password complexity (per policy, e.g. length and character mix), updates hash and password-updated timestamp, records an audit entry (e.g. USER_PASSWORD_CHANGE), and invalidates all existing refresh tokens for the user. Audit OldValue/NewValue MUST NOT contain password or hash.
- **FR-010**: On failed login, system MUST increment failed-attempt count; after N failures (e.g. 5) system MUST set account as locked (e.g. IsLocked, LockoutUntil for e.g. 15 minutes) and reject login when locked. When LockoutUntil is in the past, the account is unlocked and the next login attempt is evaluated normally. On successful login system MUST reset failed-attempt count. Lockout MUST use the user fields defined in the data model (e.g. FailedLoginAttempts, IsLocked, LockoutUntil).
- **FR-011**: All authentication-related audit events MUST use canonical ActionType values from the LDM (e.g. USER_LOGIN, USER_LOGOUT, USER_PASSWORD_CHANGE). User registration is out of scope, so USER_CREATE is not required for this feature. Entries MUST be written to the audit log with EntityName USER, EntityId, OldValue/NewValue per policy; MUST NOT store password or hash in snapshots. ChangedBy and TenantId MUST be populated where applicable.

### Key Entities

- **User**: Identity with email, stored credential hash, status (active/locked), and link to tenants and groups. Referenced by current user and audit.
- **Current user (session)**: Runtime view of the authenticated user: user id, tenant id (e.g. primary), is_system_user, effective permission keys. Built from token claims or from permission resolution.
- **Refresh token (opaque)**: Token issued at login or refresh; stored as hash (e.g. SHA-256); used for refresh and logout; supports rotation and revocation.
- **Audit log entry**: Records auth events (login, logout, password change) with canonical ActionType, EntityName USER, EntityId, and optional OldValue/NewValue (never containing password or hash). User registration is out of scope; USER_CREATE is not in scope for this feature.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Under normal load, p95 response time for login and for token refresh is ≤ 2 seconds; users can complete sign-in with valid credentials and receive a token within that target.
- **SC-002**: Failed login never reveals whether the email or password was wrong (generic error message and no differentiator in logs or responses).
- **SC-003**: All authentication events (successful login, failed login, logout, password change) are recorded in the audit log with canonical action types and without storing credentials.
- **SC-004**: Protected endpoints reject requests with missing, invalid, or expired token with 401 and reject requests with insufficient permissions with 403; responses are structured and no secrets appear in logs.
- **SC-005**: After N consecutive failed login attempts, the account is locked for the defined duration; successful login resets the failed-attempt count.
- **SC-006**: Token refresh rotates the refresh token (old invalidated, new issued); reuse of an already-used refresh token is rejected with 401.
- **SC-007**: Change-password flow updates the credential and audit only; audit snapshots and logs contain no password or hash.

## Assumptions

- The data model (USERS, REFRESH_TOKENS, AUDIT_LOG, TENANT_USERS, USER_GROUP_USERS, GROUP_ROLES, ROLES, ROLE_MODULE_PERMISSIONS, MODULE_PERMISSIONS) exists and is aligned with the Logical Data Model and FRD (e.g. Phase 2 columns for lockout and refresh tokens).
- Email is the user identifier for login; password is verified against the stored hash (e.g. bcrypt or Argon2 per FRD §5.0.5).
- Primary tenant for the token is defined by product policy (e.g. first active tenant association).
- Lockout parameters (N failures, lockout duration) follow FRD §5.0.6 (e.g. 5 attempts, 15 minutes) unless overridden by configuration.
- API paths and request/response shapes align with FRD §5.0 (e.g. login, logout, change-password, refresh); implementations may use a versioned prefix (e.g. /api/v1).
- User registration (public self-service) is out of scope for this feature; users are created via admin or other flows (e.g. future User Management APIs).

## Seed / bootstrap credentials (source of truth)

The seed creates a single **System Admin** user for dev/test. Email and password are defined in **`backend/app/db/init_db.py`** (`SYSTEM_EMAIL` and the literal passed to `hash_password`). These values are for bootstrap only and should be changed when actually using the system or for production.

- **Source of truth**: `backend/app/db/init_db.py` (constants `SYSTEM_EMAIL` and the seed password string).
- **Why the seed email format**: The login API validates the request body with Pydantic `EmailStr`, which rejects special-use domains (e.g. `system@system.local`). The seed email is therefore set to a validator-acceptable address so login works without code changes to validation.
- **Current dev seed** (as of 2026-03-09): email `vaibhavshinderrx@gmail.com`, password `SystemPass1!`. All quickstarts, manual testing guides, and tests that reference the seeded System Admin must use these values or import `SYSTEM_EMAIL` from `app.db.init_db`.

### Changelog / alignment

- **2026-03-09**: Seed email changed from `system@system.local` to a validator-acceptable email (`vaibhavshinderrx@gmail.com`) so that login via POST /api/v1/auth/login succeeds (422 was caused by email-validator rejecting `.local`). Spec, quickstarts, and subspec docs updated to keep spec as source of truth; implementation remains in init_db.

## Dependencies

- Existing USERS table with PasswordHash, FailedLoginAttempts, IsLocked, LockoutUntil, LastLoginAt, PasswordUpdatedAt, IsActive, and tenant association (TENANT_USERS).
- REFRESH_TOKENS table with TokenHash, ExpiresAt, IsRevoked, RevokedAt (and UserId) for refresh and logout.
- AUDIT_LOG table with ActionType, EntityName, EntityId, OldValue, NewValue, ChangedBy, TenantId, ChangedAt.
- Permission model and tables: USER_GROUP_USERS, GROUP_ROLES, ROLE_MODULE_PERMISSIONS, MODULE_PERMISSIONS, and ROLES, for resolving effective permissions when not embedded in the token.
- FRD §5.0 (Authentication and Authorization) and Logical Data Model canonical ActionType values and entity names.
