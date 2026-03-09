# Phase 3 & 4 Alignment Report: Plans vs Codebase, FRD, and LDM

**Reviewed:** Phase 3 (Auth Module), Phase 4 (Backend APIs)  
**References:** FRD (`CMMS_User_Management_FRD.md`), LDM (`Logical_Data_Model.md`), existing backend (models, migrations, repos, API router)  
**Conclusion:** Plans are **effective and mostly well-aligned**. Several corrections will make the specs FRD/LDM-accurate and avoid rework during implementation.

**Updates applied (prompts + FRD):** Phase 3 and Phase 4 prompt documents have been updated per this report. FRD markdown has been updated with Assumption 9 (API versioning) and §5.1.4/§5.0.8 path and TenantCode clarifications. See end of this file for a concise change list for FRD/LDM (and PDF sync).

---

## 1. Codebase Readiness

### 1.1 Phase 3 (Auth) — Data layer is ready

- **USERS:** Model has `failed_login_attempts`, `is_locked`, `lockout_until`, `last_login_at`, `password_updated_at` (LDM-aligned). Migration 001 creates the table; `password_hash` is nullable in DB (for Okta-only users); for Phase 3 internal auth, ensure login only for users with `auth_provider='LOCAL'` and non-null `password_hash`.
- **REFRESH_TOKENS:** Model and migration 009 exist; columns match LDM (TokenHash, ExpiresAt, IsRevoked, RevokedAt). Phase 3 optional refresh and logout can use this table.
- **AUDIT_LOG:** Model and migration 007 (+ 008 fix) exist. `ActionType` and `EntityName` in `app/models/enums.py` use **canonical** LDM values (`TENANT_CREATE`, `USER_LOGIN`, `GROUP_MEMBER_ADDED`, etc.), not past tense. Audit writes in Phase 3 must use these enums and **never** put PasswordHash in OldValue/NewValue.
- **Permission path:** Repos exist for TenantUser, UserGroupUser, GroupRole, Role, RoleModulePermission, ModulePermission. Phase 3 “effective permissions” resolution (User → TENANT_USERS → USER_GROUP_USERS → GROUP_ROLES → ROLES → MODULE_PERMISSIONS) can be implemented as a service that joins these; no schema gap.
- **Seed:** `init_db.seed()` creates a system user; option (b) was adopted (default hashed password for dev/test). **Backtrack (2026-03-09):** Seed email was later changed from `system@system.local` to a validator-acceptable address (see spec 006 § Seed / bootstrap credentials) so login API accepts it; current dev seed is in `backend/app/db/init_db.py` (`SYSTEM_EMAIL`).

### 1.2 Phase 4 (Backend APIs) — Repos and models ready

- **Tenant, User, UserGroup, Role, ModulePermission:** Models and repos exist. Tenant has full contact fields (primary/secondary) per LDM. User has optional `password_hash`; Phase 4 user-create must accept password and store bcrypt hash.
- **Mapping tables:** TenantUser, UserGroupUser, GroupRole, RoleModulePermission — all present with repos. CRUD and status flows can be built on top.
- **API router:** `api_v1_router` at `/api/v1` is in place; no auth routes yet. Phase 4 can mount tenants, users, user-groups, roles, permissions under this prefix.

---

## 2. Phase 3 (Auth) — Alignment Fixes

### 2.1 FRD / LDM alignment

| Item | Phase 3 prompt | FRD / LDM | Recommendation |
|------|----------------|-----------|----------------|
| **Login path** | `/api/v1/auth/login` | FRD §5.0.8: `POST /api/auth/login` | Keep `/api/v1/auth/login`; project standard is versioned prefix (constitution, `api_v1_router`). Note in spec: “FRD documents `/api/auth`; implementation uses `/api/v1/auth`.” |
| **JWT claims** | sub, email, tenant_id, is_system_user, exp, iat, iss | FRD §5.0.8: also **permissions** (derived permission keys) | Add to spec: access token claims include **permissions** (list of permission keys) per FRD; either embed in JWT or resolve on each request and document choice. |
| **Lockout** | 5 failures → 15 min | FRD §5.0.6: same | No change. |
| **Audit** | USER_LOGIN, USER_LOGOUT; no PasswordHash in snapshots | FRD §5.0.7, §5.6; LDM ActionType | Aligned. Use `ActionType.USER_LOGIN`, `ActionType.USER_LOGOUT` from `enums.py`. |
| **Change password** | Not in Phase 3 prompt | FRD §5.0.10: `POST /api/auth/change-password` | Optional for Phase 3: add change-password endpoint and audit `USER_PASSWORD_CHANGE` so auth module is FRD-complete; otherwise schedule in a follow-up and call out in spec. |
| **Refresh** | Optional | FRD §5.0.11: rotation, TokenHash, REFRESH_TOKENS | Aligned. Implementation must follow FRD (hash with SHA-256, rotate on use, revoke on logout). |

### 2.2 Dependency and output path

- **Dependency:** Phase 3 says “Phase 2 done (data layer with USERS.password_hash, AUDIT_LOG, models and repos).” Current state is post–005 (schema/ldm alignment): migrations 008–010 (audit fix, refresh_tokens, user_preferences) and full LDM alignment are in place. Treat “Phase 2” as “data layer and schema per LDM” — **satisfied**.
- **Output path:** Phase 3 says `.specify/specs/003-auth-module/`. Repo uses `specs/` (e.g. `specs/002-db-migrations-auth-audit`, `specs/005-schema-ldm-alignment`). Existing 003/004 are Docker and stack startup. Recommend **new** spec folder, e.g. `specs/006-auth-module/`, to avoid overwriting; or align naming with your convention (e.g. `specs/003-auth-module` if 003 is reassigned).

---

## 3. Phase 4 (Backend APIs) — Alignment Fixes

### 3.1 Tenant API (FRD §5.1)

| Item | Phase 4 prompt | FRD / LDM | Recommendation |
|------|----------------|-----------|----------------|
| **Create body** | (tenantName, tenantCode, description) | FRD §5.1.4: **No tenantCode** in request. TenantCode is **system-generated**. Request: tenantName, description, **primaryContactName**, **primaryContactEmail**, **primaryContactPhone**, secondary* optional. | **Correct spec:** POST create accepts **tenantName, description, primaryContactName, primaryContactEmail, primaryContactPhone**, and optional secondary contact fields. **Backend generates TenantCode** (unique); return it in response. 409 on duplicate TenantName (case-insensitive per LDM). |
| **Update body** | tenantName, description only | FRD §5.1.5: also **updatedAt** (optimistic lock), **primaryContactName**, **primaryContactEmail**, **primaryContactPhone**, secondary* (all optional on update). | Add **updatedAt** and contact fields to PUT body; TenantCode immutable. |
| **Audit ActionType** | TENANT_CREATED, TENANT_UPDATED, TENANT_STATUS_CHANGED | FRD §5.1.9, LDM: **TENANT_CREATE**, **TENANT_UPDATE**, **TENANT_ACTIVATE**, **TENANT_DEACTIVATE** | Use canonical values: **TENANT_CREATE**, **TENANT_UPDATE**, **TENANT_ACTIVATE**, **TENANT_DEACTIVATE** (not CREATED/UPDATED/STATUS_CHANGED). Codebase `enums.py` already has these. |
| **List default filter** | — | FRD §5.1.3: when **isActive** not provided, return **only active** tenants; pass `isActive=false` to include inactive. | Add to spec: default behaviour for list when isActive is omitted = active only. |

### 3.2 User API (FRD §5.2)

| Item | Phase 4 prompt | FRD / LDM | Recommendation |
|------|----------------|-----------|----------------|
| **Create body** | (firstName, lastName, email, tenantId, groupIds) | FRD §5.2.4: also **password** (required; min 8 chars, complexity; hashed with bcrypt). | **Add password** to POST /users body; validate per FRD §5.0.5; store only hash; never log or audit plaintext. |
| **Audit group events** | USER_GROUP_ASSIGNED / USER_GROUP_REMOVED | FRD §5.2.9, LDM: **GROUP_MEMBER_ADDED**, **GROUP_MEMBER_REMOVED** | Use **GROUP_MEMBER_ADDED** and **GROUP_MEMBER_REMOVED** in audit. `enums.py` already has these. |
| **Audit user events** | USER_CREATED, USER_UPDATED, USER_STATUS_CHANGED | LDM: **USER_CREATE**, **USER_UPDATE**, **USER_ACTIVATE**, **USER_DEACTIVATE** | Use **USER_CREATE**, **USER_UPDATE**, **USER_ACTIVATE**, **USER_DEACTIVATE**. |

### 3.3 User Group API (FRD §5.3)

- **Audit:** Use **GROUP_CREATE**, **GROUP_UPDATE**, **GROUP_ACTIVATE**, **GROUP_DEACTIVATE**, **GROUP_MEMBER_ADDED**, **GROUP_MEMBER_REMOVED** (not CREATED/UPDATED/STATUS_CHANGED). Aligned with `enums.py`.
- **Deactivation:** “No active users in group” → 400: matches FRD §5.3.6.

### 3.4 Role API (FRD §5.4)

- **Audit:** Use **ROLE_CREATE**, **ROLE_UPDATE**, **ROLE_ACTIVATE**, **ROLE_DEACTIVATE**, **ROLE_PERMISSION_ASSIGN**, **ROLE_PERMISSION_REMOVE** (LDM). `enums.py` has ROLE_PERMISSION_ASSIGN / ROLE_PERMISSION_REMOVE; use these instead of “PERMISSION_ASSIGNED/REMOVED” in narrative.
- **Role update:** At least one permission required; invalid/inactive permissionId → 400: matches FRD.

### 3.5 Permission API (FRD §5.5)

- GET /permissions, System Admin only (IsSystemUser), 403 otherwise: aligned.
- Pagination (pageNumber, pageSize max 100), search (ModuleName/PermissionKey), isActive: aligned.

### 3.6 Cross-cutting

- **Structured errors:** errorCode, message; 401/403/404/409/400: aligned with FRD.
- **Audit:** ChangedBy from JWT, TenantId where applicable; no PasswordHash in OldValue/NewValue: aligned.
- **GET /api/audit-logs:** FRD §5.6.4 defines this. Phase 4 prompt does not. Decide whether 004 includes **read** audit log API or defers it; if in scope, add GET /api/v1/audit-logs with filters (entityName, entityId, actionType, changedBy, startDate, endDate, tenantId) and pagination.

---

## 4. API Path Prefix

- **FRD:** Uses `/api/tenants`, `/api/auth/login`, etc. (no version segment).
- **Codebase & constitution:** Versioned prefix `/api/v1`, OpenAPI at `/api/v1/openapi.json`.
- **Recommendation:** Implement all Phase 3 and Phase 4 routes under **`/api/v1`** (e.g. `/api/v1/auth/login`, `/api/v1/tenants`, `/api/v1/users/me`). Specify in each spec: “Paths are under `/api/v1`; FRD may refer to `/api/` for brevity.”

---

## 5. Summary: Are the Plans Effective and Best?

- **Phase 3:** The plan is **effective**. Order (login → JWT validate → get_current_user + permission resolution → require_permission → GET /users/me → audit + optional refresh/lockout) is correct. Fixes: (1) JWT claims include permissions per FRD or document resolution strategy, (2) optionally include change-password in Phase 3 or explicitly defer, (3) clarify spec output path vs existing 003/004.
- **Phase 4:** The plan is **effective** and dependency order (Tenants → Users → Groups → Roles → Permissions) is right. Fixes: (1) **Tenant create:** no tenantCode in request; add required contact fields; backend generates TenantCode. (2) **Tenant update:** add updatedAt and contact fields. (3) **User create:** add password; hash with bcrypt. (4) **Audit ActionTypes:** use canonical LDM names (e.g. TENANT_CREATE not TENANT_CREATED; TENANT_ACTIVATE/DEACTIVATE not TENANT_STATUS_CHANGED; GROUP_MEMBER_ADDED/REMOVED not USER_GROUP_ASSIGNED/REMOVED). (5) **List default:** when isActive omitted, return only active by default for tenants (and consider same for users/groups/roles if FRD implies it). (6) Decide scope of GET audit-logs.

Applying these corrections in the **specify** step (or in a short pre-spec checklist) will keep Phase 3 and Phase 4 specs aligned with the FRD and LDM and avoid rework during implementation.

---

## Changes applied to phase prompts and FRD

### Phase 3 prompt (`03-phase-3-auth-module.md`)
- Output path set to `specs/006-auth-module`; dependency wording updated for post–005 schema.
- JWT claims: added **permissions** (derived permission keys) per FRD §5.0.8; get_current_user can use claims or resolve.
- **Change password** in scope: POST /api/v1/auth/change-password, USER_PASSWORD_CHANGE audit, no password in OldValue/NewValue.
- **Refresh/logout** spelled out: REFRESH_TOKENS, TokenHash SHA-256, rotation per FRD §5.0.11.
- Audit: LDM canonical ActionType (USER_LOGIN, USER_LOGOUT, USER_PASSWORD_CHANGE, USER_CREATE if register).
- Success criteria and verification updated for /api/v1 paths and change-password.

### Phase 4 prompt (`04-phase-4-backend-apis.md`)
- Output path set to `specs/007-backend-apis`.
- **Tenant create:** no tenantCode in request; body = tenantName, description, primaryContactName/Email/Phone (required), secondary* optional; backend generates TenantCode; 409 on duplicate name.
- **Tenant update:** updatedAt + contact fields (optional on update); TenantCode immutable.
- **Tenant list:** when isActive omitted, return only active (FRD §5.1.3).
- **User create:** password required; validate per §5.0.5; bcrypt; never in logs/audit.
- **Audit:** all LDM canonical ActionType (TENANT_CREATE/UPDATE/ACTIVATE/DEACTIVATE; USER_CREATE/UPDATE/ACTIVATE/DEACTIVATE, GROUP_MEMBER_ADDED/REMOVED; ROLE_* and ROLE_PERMISSION_ASSIGN/REMOVE).
- **Cross-cutting:** list default filter where FRD specifies; optional GET /api/v1/audit-logs per §5.6.4.
- Verification checklist updated for tenant create (no tenantCode), user password, and canonical audit.

### FRD markdown (`CMMS_User_Management_FRD.md`)
- **Assumption 9 (new):** API paths in the document are logical; implementations may use a versioned prefix (e.g. `/api/v1`); contract unchanged.
- **§5.0.8 Login:** Note that implementation may use e.g. `/api/v1/auth/login` (per Assumption 9).
- **§5.1.4 Create Tenant:** Explicit “Do not send TenantCode; system generates it and returns it in response (Assumption 8).” POST path note for versioned prefix.

### If you maintain the FRD PDF (`CMMS – User Management Module – FRD 1.pdf`)
- Add an assumption equivalent to Assumption 9 (versioned API prefix allowed).
- In the Create Tenant section, state that TenantCode is not supplied by the caller and is returned in the response.
- Optionally add a one-line note under the Login API that the path may be implemented as `/api/v1/auth/login`.

### LDM (`Logical_Data_Model.md`, `Logical+Data+Model 1.pdf`)
- No edits required. ActionType and table definitions already match the canonical values used in the phase prompts. If you maintain an LDM PDF, no sync needed for this round.
