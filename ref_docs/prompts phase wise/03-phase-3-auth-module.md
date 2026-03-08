# Phase 3 — Auth Module: Own JWT, Login, Current User & Audit

**Feature:** CMMS-owned authentication and authorization: login API (email + password → JWT), JWT validation, get_current_user from token, require_permission, GET /api/v1/users/me. No Okta; no mock. Auth events (login success/failure, registration if present) audit-logged per FRD. Optional: refresh token, lockout after failed attempts per FRD.

**Dependencies:** Phase 2 done (data layer with USERS, REFRESH_TOKENS, AUDIT_LOG, models and repos; schema aligned with LDM e.g. after 005-schema-ldm-alignment).

**Output artifacts:** `specs/006-auth-module/spec.md`, `plan.md`, `tasks.md` (use 006 to avoid clashing with existing specs/003–005).

**Reference:** Constitution (Principle VIII security). **FRD:** `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§2.2 permission path, §5.x audit, account lock if specified). **Logical Data Model:** `ref_docs/Logical+Data+Model 1.pdf` (USERS, permission resolution path).

---

## Input reference

| Step    | FRD | Data model | Constitution | Design system | Figma | Other |
|---------|-----|------------|--------------|---------------|-------|-------|
| Specify | **Yes** (§2.2, §5.x audit, lockout) | **Yes** (USERS, permission chain) | **Yes** | No | No | — |
| Clarify | Yes (if asked) | Yes (if asked) | Yes | No | No | **Spec** |
| Plan    | Optional | Optional | **Yes** | No | No | **Spec** |
| Tasks   | No | No | Optional | No | No | **Spec**, **Plan** |
| Implement | No | No | No | No | No | **Tasks**, **Spec** |

---

## Step 1: Specify

**Command:** `/speckit.specify`  
**When:** After Phase 2. Attach FRD and LDM for permission model and audit.

**Prompt to paste:**

> /speckit.specify
>
> I am implementing our own authentication and authorization for the CMMS User Management module (no Okta, no mock). The constitution is at `.specify/memory/constitution.md` (Principle VIII). The FRD is at `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§2.2 permission resolution, §5.x audit, account lockout if defined). The Logical Data Model is at `ref_docs/Logical+Data+Model 1.pdf` (USERS, TENANT_USERS, USER_GROUP_USERS, GROUP_ROLES, ROLES, MODULE_PERMISSIONS). Phase 2 (data layer, migrations, repos) is done. Ensure this spec aligns with FRD and LDM for permission path and audit.
>
> ### What I'm Building
>
> **1. Login API**  
> POST /api/v1/auth/login: body email + password. Validate against USERS and password_hash (bcrypt). If user inactive or locked (per FRD lockout) → 401. On success: issue JWT with claims per FRD §5.0.8: sub (user_id), email, tenant_id (primary tenant), is_system_user, permissions (derived permission keys), exp, iat, iss. Return 200 with access_token, token_type Bearer, expires_in. Optionally refresh_token. Update last_login_at. Never log or return password. Audit: ActionType USER_LOGIN on success; optionally log failed attempt (without revealing credentials).
>
> **2. JWT validation and get_current_user**  
> Protected requests: extract Bearer token; validate signature and exp (and iss/aud if configured). Build CurrentUser from claims (user_id, tenant_id, is_system_user, permissions). If permissions are not in token, resolve effective permissions per FRD §2.2 (User → TENANT_USERS → USER_GROUP_USERS → GROUP_ROLES → ROLES → MODULE_PERMISSIONS). Missing/invalid/expired token → 401. Dependency-injectable get_current_user used by all protected routes.
>
> **3. require_permission and GET /api/v1/users/me**  
> require_permission(permission_key) Depends(get_current_user); 403 if permission_key not in current user's effective permissions. GET /api/v1/users/me returns current user and permission keys (same shape as needed by frontend). Structured 401/403 responses; no secrets in logs.
>
> **4. Refresh, logout, change password**  
> POST /api/v1/auth/refresh: body refresh_token; validate via REFRESH_TOKENS (TokenHash SHA-256); rotate token per FRD §5.0.11 (invalidate old, issue new); 401 if expired/revoked. POST /api/v1/auth/logout: body refresh_token; revoke in REFRESH_TOKENS; 204. Audit USER_LOGOUT. POST /api/v1/auth/change-password (FRD §5.0.10): body currentPassword, newPassword; validate current, apply complexity per §5.0.5; update hash and PasswordUpdatedAt; audit USER_PASSWORD_CHANGE; OldValue/NewValue must NOT contain password or hash. Optional: POST /api/v1/auth/register — audit ActionType USER_CREATE (canonical LDM name).
>
> **5. Lockout (if in FRD)**  
> On failed login: increment failed_login_attempts; after N failures (e.g. 5) set is_locked and lockout_until (e.g. 15 min). Reject login when locked. On success reset failed_login_attempts. Use USERS columns from Phase 2 (FailedLoginAttempts, IsLocked, LockoutUntil).
>
> **6. Audit**  
> All auth events use LDM canonical ActionType values: USER_LOGIN, USER_LOGOUT, USER_PASSWORD_CHANGE, USER_CREATE (if register). Written to AUDIT_LOG with EntityName USER, EntityId, OldValue/NewValue per FRD; never store PasswordHash in snapshots. Populate ChangedBy and TenantId where applicable.
>
> ### User Stories
>
> - **As a user**, I log in with email and password and receive a JWT; I call GET /users/me with Bearer token and see my profile and permissions.
> - **As a developer**, I use get_current_user and require_permission on routes; 401 without valid token, 403 without permission.
> - **As an auditor**, I see structured audit entries for login, logout, and registration.
>
> ### Success Criteria
>
> - [ ] POST /api/v1/auth/login with valid credentials returns 200 with access_token (JWT) and claims per FRD (sub, email, tenant_id, is_system_user, permissions, exp).
> - [ ] POST /api/v1/auth/login with invalid credentials or inactive/locked user returns 401 (generic message; do not reveal account status).
> - [ ] Protected routes with valid Bearer return 200 when permitted; missing/invalid token → 401; missing permission → 403.
> - [ ] GET /api/v1/users/me with valid token returns current user and permissions.
> - [ ] POST /api/v1/auth/change-password updates hash and writes USER_PASSWORD_CHANGE audit; no password in OldValue/NewValue.
> - [ ] Audit log entries for USER_LOGIN, USER_LOGOUT, USER_PASSWORD_CHANGE (and USER_CREATE if register); no PasswordHash in snapshots.
> - [ ] Lockout per FRD §5.0.6 (5 failures → 15 min).
>
> ### Out of Scope
>
> - Okta or external IdP.
> - Tenant/User/Group/Role REST APIs (Phase 4).
> - Frontend login UI (Phase 5).

---

## Steps 2–7 (summary)

- **Clarify:** FRD + LDM + Spec for permission resolution or audit details.
- **Plan:** Constitution + Spec; order: login API → JWT issue/validate (claims include permissions per FRD) → get_current_user + permission resolution → require_permission → GET /users/me → refresh, logout, change-password → audit + lockout.
- **Tasks:** Spec + Plan.
- **Implement:** Tasks + Spec; verify login, /users/me, 401/403, and audit entries.

---

## Verification

- [ ] POST /api/v1/auth/login returns JWT; invalid/inactive/locked → 401 (generic message).
- [ ] get_current_user and require_permission enforce 401/403.
- [ ] GET /api/v1/users/me returns user and permissions with valid token.
- [ ] POST /api/v1/auth/change-password and refresh/logout work; audit USER_PASSWORD_CHANGE, USER_LOGOUT; no password in snapshots.
- [ ] Audit log has USER_LOGIN (and USER_LOGOUT, USER_PASSWORD_CHANGE); no password in snapshots.
- [ ] Lockout per FRD §5.0.6 (5 failures → 15 min).
