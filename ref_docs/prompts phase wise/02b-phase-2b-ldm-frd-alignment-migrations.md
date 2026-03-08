# Phase 2b — LDM & FRD Alignment: Schema Corrections, Missing Tables & Enum Canonicalization

**Feature:** Close the gap between the updated Logical Data Model (LDM) / Functional Requirements Document (FRD) and the existing Phase 2 database schema and ORM layer. This phase is **purely additive and corrective** — no business logic, no API routes, no auth. It must be completed in full before Phase 3 (Auth Module) so that the auth implementation writes correct enum values, uses the right primary key column name, and can use the REFRESH_TOKENS table.

**Dependencies:** Phase 2 done (Alembic wired, all Phase 2 migrations applied, ORM models in `backend/app/models/`, async session, repo layer). Phase 3 (auth module) NOT yet started.

**Output artifacts:** Three new Alembic migrations (`008`, `009`, `010`), two new ORM models (`RefreshToken`, `UserPreferences`), updated `AuditLog` model field name, updated `ActionType` enum with canonical values, updated `models/__init__.py`.

**Reference:** **FRD (updated):** `ref_docs/CMMS_User_Management_FRD.md`. **LDM (updated):** `ref_docs/Logical_Data_Model.md`. **Existing migrations:** `backend/alembic/versions/007_create_audit_log.py`, `006_create_mapping_tables.py`. **Existing ORM:** `backend/app/models/audit_log.py`, `backend/app/models/enums.py`.

---

## 1. What Changed in the FRD and LDM — and Why It Matters

The following changes were made to the reference documents **after** Phase 2 migrations were written. The table below ties each document change to its concrete codebase impact.

### 1.1 AUDIT_LOG Table Corrections

LDM requires 8 indexes on AUDIT_LOG. Migration 007 created the table with the wrong PK name and only 4 of the 7 non-PK indexes. **Migration 008** (corrective) fixes all of the following:

| # | Document change | Codebase impact |
|---|-----------------|-----------------|
| 1 | PK renamed `AuditLogId` → `AuditId` | Migration 007 created column `audit_log_id`; DB column must be renamed to `audit_id`. ORM model field must be renamed accordingly. |
| 2 | Added `IDX_EntityId` (standalone index on `entity_id`) | Migration 007 only has a **compound** index on `(entity_name, entity_id)`. A standalone `entity_id` index is missing; required for queries filtering by `entity_id` alone (e.g. "all audit events for user X"). |
| 3 | Added `IDX_ActionType` (index on `action_type`) | Migration 007 has no index on `action_type`. Required for common query patterns such as "all USER_LOGIN events" or filtering audit logs by action type in the admin UI. |
| 4 | Added `IDX_TenantId` (index on `tenant_id`) | Migration 007 has no index on `tenant_id`. LDM and FRD §5.6.7 require it for tenant-scoped audit queries (e.g. "all audit events for tenant X"). |
| 5 | Index names `IDX_CreatedAt` / `IDX_CreatedBy` → `IDX_ChangedAt` / `IDX_ChangedBy` | Migration 007 already used `changed_at` / `changed_by` as column names; index names in code are already correct. **No action needed.** |
| 6 | Removed LOGIN/LOGOUT from OldValue/NewValue NULL scenario prose | `USER_LOGIN` / `USER_LOGOUT` remain valid ActionType enum values. The prose cleanup is doc-only; no migration needed. |

### 1.2 ActionType Enum — Canonical Value Rename

The FRD sections 5.1.9, 5.2.9, 5.3.9, 5.4.9, 5.5.7, and 5.0.10 now define **canonical string values** for every ActionType. The existing `enums.py` uses a different naming convention (past-tense, verbose). Since `action_type` is stored as `VARCHAR(50)` in PostgreSQL (not a DB-level ENUM type), this is a **Python-only change** — no migration SQL is needed. However, since no audit rows have been written yet (auth and business APIs are Phase 3+), there is no data migration either.

| Current enum value | Canonical value (FRD/LDM) | Notes |
|-------------------|--------------------------|-------|
| `TENANT_CREATED` | `TENANT_CREATE` | |
| `TENANT_UPDATED` | `TENANT_UPDATE` | |
| `TENANT_ACTIVATED` | `TENANT_ACTIVATE` | |
| `TENANT_DEACTIVATED` | `TENANT_DEACTIVATE` | |
| `USER_CREATED` | `USER_CREATE` | |
| `USER_UPDATED` | `USER_UPDATE` | |
| `USER_ACTIVATED` | `USER_ACTIVATE` | |
| `USER_DEACTIVATED` | `USER_DEACTIVATE` | |
| `USER_LOGIN` | `USER_LOGIN` | **unchanged** |
| `USER_LOGOUT` | `USER_LOGOUT` | **unchanged** |
| *(missing)* | `USER_PASSWORD_CHANGE` | New — required by FRD §5.0.10 |
| `USER_GROUP_CREATED` | `GROUP_CREATE` | |
| `USER_GROUP_UPDATED` | `GROUP_UPDATE` | |
| `USER_GROUP_ACTIVATED` | `GROUP_ACTIVATE` | |
| `USER_GROUP_DEACTIVATED` | `GROUP_DEACTIVATE` | |
| `MEMBER_ADDED` | `GROUP_MEMBER_ADDED` | |
| `MEMBER_REMOVED` | `GROUP_MEMBER_REMOVED` | |
| `ROLE_CREATED` | `ROLE_CREATE` | |
| `ROLE_UPDATED` | `ROLE_UPDATE` | |
| `ROLE_ACTIVATED` | `ROLE_ACTIVATE` | |
| `ROLE_DEACTIVATED` | `ROLE_DEACTIVATE` | |
| `PERMISSION_ASSIGNED` | `ROLE_PERMISSION_ASSIGN` | |
| `PERMISSION_REVOKED` | `ROLE_PERMISSION_REMOVE` | |
| `PERMISSION_CREATED` | `PERMISSION_CREATE` | |
| `PERMISSION_ACTIVATED` | `PERMISSION_ACTIVATE` | |
| `PERMISSION_DEACTIVATED` | `PERMISSION_DEACTIVATE` | |
| `PERMISSION_UPDATED` | `PERMISSION_UPDATE` | |

**Why this must be done before Phase 3:** Phase 3 auth code will write `USER_LOGIN`, `USER_LOGOUT`, and `USER_PASSWORD_CHANGE` audit entries. If the enum values are wrong at that point, the audit layer will silently store incorrect strings or fail validation. Fix it now while there is zero data in the table.

### 1.3 REFRESH_TOKENS Table — New, Completely Missing

FRD §5.0.11 defines token rotation via a `REFRESH_TOKENS` table. LDM has the full table definition. **This table does not exist anywhere in the current codebase** (no migration, no ORM model). The auth module (Phase 3) cannot implement refresh or logout without it.

| Column | Type | Constraints |
|--------|------|-------------|
| `refresh_token_id` | UUID | PK |
| `user_id` | UUID | NOT NULL, FK → users.user_id |
| `token_hash` | VARCHAR(255) | NOT NULL — SHA-256 hash of the issued token, never plaintext |
| `expires_at` | TIMESTAMP | NOT NULL (UTC) |
| `is_revoked` | BOOLEAN | NOT NULL DEFAULT FALSE |
| `created_at` | TIMESTAMP | NOT NULL (UTC) |
| `revoked_at` | TIMESTAMP | NULL until revoked |

**Indexes:** `PK_RefreshTokenId`, `IDX_UserId`, `IDX_TokenHash` (used on every refresh/logout lookup), `IDX_IsRevoked` (filter active tokens), `IDX_ExpiresAt` (token cleanup jobs).

### 1.4 USER_PREFERENCES Table — New, Completely Missing

LDM defines a `USER_PREFERENCES` table. FRD §2.3 explicitly notes it is **out of API scope for this release** but the schema is frozen and the table must exist. It does not exist in any current migration.

| Column | Type | Constraints |
|--------|------|-------------|
| `user_id` | UUID | PK, FK → users.user_id |
| `email_notifications_enabled` | BOOLEAN | NOT NULL DEFAULT TRUE |
| `sms_notifications_enabled` | BOOLEAN | NOT NULL DEFAULT FALSE |
| `timezone` | VARCHAR(100) | NOT NULL DEFAULT 'UTC' |
| `temperature_unit` | VARCHAR(10) | NOT NULL DEFAULT 'C' |
| `vibration_unit` | VARCHAR(20) | NOT NULL DEFAULT 'mm/s' |
| `pressure_unit` | VARCHAR(20) | NOT NULL DEFAULT 'bar' |
| `volume_unit` | VARCHAR(20) | NOT NULL DEFAULT 'L' |
| `created_at` | TIMESTAMP | NOT NULL |
| `created_by` | UUID | FK → users.user_id |
| `updated_at` | TIMESTAMP | NULL |
| `updated_by` | UUID | FK → users.user_id |

No indexes beyond the PK (single-row-per-user table). No API routes or business logic in this phase.

### 1.5 API Path Changes — No DB Impact

FRD §5.0.8–5.0.11, §8 changed auth endpoint paths from `/api/v1/auth/*` → `/api/auth/*`. This is a **routing decision only** — zero DB or migration impact. It will be applied during Phase 3 when routes are written.

---

## 2. Full Gap Summary (What Needs to Be Done)

| # | Category | File(s) | Action |
|---|----------|---------|--------|
| 1 | DB Migration | `backend/alembic/versions/008_fix_audit_log.py` | Rename column `audit_log_id` → `audit_id`; add `IDX_EntityId`, `IDX_ActionType`, `IDX_TenantId` (three new indexes) |
| 2 | DB Migration | `backend/alembic/versions/009_create_refresh_tokens.py` | Create `refresh_tokens` table with all columns and indexes |
| 3 | DB Migration | `backend/alembic/versions/010_create_user_preferences.py` | Create `user_preferences` table with all columns |
| 4 | ORM Model | `backend/app/models/audit_log.py` | Rename field `audit_log_id` → `audit_id` |
| 5 | ORM Enum | `backend/app/models/enums.py` | Replace all ActionType values with canonical strings; add `USER_PASSWORD_CHANGE` |
| 6 | New ORM Model | `backend/app/models/refresh_token.py` | New `RefreshToken` SQLModel matching `refresh_tokens` table |
| 7 | New ORM Model | `backend/app/models/user_preferences.py` | New `UserPreferences` SQLModel matching `user_preferences` table |
| 8 | Package export | `backend/app/models/__init__.py` | Export `RefreshToken`, `UserPreferences` |

**What does NOT change:** No changes to `TENANTS`, `USERS`, `USER_GROUPS`, `ROLES`, `MODULE_PERMISSIONS`, or any mapping table (`TENANT_USERS`, `USER_GROUP_USERS`, `GROUP_ROLES`, `ROLE_MODULE_PERMISSIONS`). No changes to repositories, services, or any API routes.

---

## 3. Input Reference

| Step | FRD | LDM | Constitution | Other |
|------|-----|-----|--------------|-------|
| Specify | **Yes** (§2.3, §5.0.10, §5.0.11, §5.6.2, §6.2) | **Yes** (AUDIT_LOG, REFRESH_TOKENS, USER_PREFERENCES, ActionType enum) | Yes | Existing migrations 007/006, `enums.py`, `audit_log.py` |
| Clarify | Yes | Yes | Yes | Spec |
| Plan | Optional | **Yes** | **Yes** | Spec |
| Tasks | No | No | No | Spec, Plan |
| Implement | No | No | No | Tasks, Spec |

---

## 4. Step 1: Specify

**Command:** `/speckit.specify`  
**When:** Immediately — before any Phase 3 auth work begins.

**Prompt to paste:**

> /speckit.specify
>
> I need to align the existing Phase 2 database schema and ORM layer with the updated Logical Data Model and FRD. Phase 2 migrations (`001`–`007`) are already applied. Phase 3 (auth module) has not started. This spec covers **schema corrections and missing tables only** — no API routes, no auth logic, no business rules.
>
> The constitution is at `.specify/memory/constitution.md`. The updated FRD is at `ref_docs/CMMS_User_Management_FRD.md`. The updated LDM is at `ref_docs/Logical_Data_Model.md`. Existing migrations are in `backend/alembic/versions/`. Existing models are in `backend/app/models/`.
>
> ### What I'm Building
>
> **Migration 008 — Fix audit_log table**
> The `audit_log` table was created in migration `007_create_audit_log`. Four corrections are required (LDM mandates PK name and all 7 non-PK indexes):
> 1. Rename primary key column `audit_log_id` → `audit_id` using `ALTER TABLE audit_log RENAME COLUMN audit_log_id TO audit_id`.
> 2. Add standalone index `idx_audit_log_entity_id` on column `entity_id` (the compound index on `(entity_name, entity_id)` already exists but does not satisfy queries on `entity_id` alone).
> 3. Add index `idx_audit_log_action_type` on column `action_type`.
> 4. Add index `idx_audit_log_tenant_id` on column `tenant_id` (required by LDM and FRD §5.6.7 for tenant-scoped audit queries).
> Migration must be reversible: downgrade renames the column back to `audit_log_id` and drops the three new indexes (`idx_audit_log_entity_id`, `idx_audit_log_action_type`, `idx_audit_log_tenant_id`).
>
> **Migration 009 — Create refresh_tokens table**
> New table `refresh_tokens` per LDM. Columns: `refresh_token_id` (UUID PK), `user_id` (UUID NOT NULL FK → users.user_id), `token_hash` (VARCHAR(255) NOT NULL — SHA-256 hash, never plaintext), `expires_at` (TIMESTAMP NOT NULL UTC), `is_revoked` (BOOLEAN NOT NULL DEFAULT FALSE), `created_at` (TIMESTAMP NOT NULL UTC), `revoked_at` (TIMESTAMP NULL). Indexes: PK, `idx_refresh_tokens_user_id`, `idx_refresh_tokens_token_hash`, `idx_refresh_tokens_is_revoked`, `idx_refresh_tokens_expires_at`. Downgrade drops the table.
>
> **Migration 010 — Create user_preferences table**
> New table `user_preferences` per LDM. Columns: `user_id` (UUID PK FK → users.user_id), `email_notifications_enabled` (BOOLEAN NOT NULL DEFAULT TRUE), `sms_notifications_enabled` (BOOLEAN NOT NULL DEFAULT FALSE), `timezone` (VARCHAR(100) NOT NULL DEFAULT 'UTC'), `temperature_unit` (VARCHAR(10) NOT NULL DEFAULT 'C'), `vibration_unit` (VARCHAR(20) NOT NULL DEFAULT 'mm/s'), `pressure_unit` (VARCHAR(20) NOT NULL DEFAULT 'bar'), `volume_unit` (VARCHAR(20) NOT NULL DEFAULT 'L'), `created_at` (TIMESTAMP NOT NULL), `created_by` (UUID FK → users.user_id), `updated_at` (TIMESTAMP NULL), `updated_by` (UUID FK → users.user_id). No additional indexes (PK is the only access pattern needed). Out of API scope per FRD §2.3 — table exists but no routes are defined here. Downgrade drops the table.
>
> **ORM: Update AuditLog model**
> In `backend/app/models/audit_log.py`: rename the SQLModel field `audit_log_id` to `audit_id`. The `__tablename__` stays `audit_log`. The DB column is `audit_id` after migration 008.
>
> **ORM: Replace ActionType enum with canonical values**
> In `backend/app/models/enums.py`: replace the full `ActionType` enum body with the canonical string values per LDM. Old values such as `TENANT_CREATED` become `TENANT_CREATE`; `MEMBER_ADDED` becomes `GROUP_MEMBER_ADDED`; `PERMISSION_ASSIGNED` becomes `ROLE_PERMISSION_ASSIGN`, etc. Add the new value `USER_PASSWORD_CHANGE`. Full mapping is documented in the phase plan. No DB migration required — `action_type` column is VARCHAR(50), not a DB-level enum. No audit rows exist in the DB yet (auth is Phase 3).
>
> **ORM: New RefreshToken model**
> New file `backend/app/models/refresh_token.py`. SQLModel table=True, `__tablename__ = "refresh_tokens"`. Fields match migration 009. Include a docstring stating `token_hash` is a SHA-256 hash and must never contain the plaintext token.
>
> **ORM: New UserPreferences model**
> New file `backend/app/models/user_preferences.py`. SQLModel table=True, `__tablename__ = "user_preferences"`. Fields match migration 010. Include a docstring noting this model is schema-frozen but has no API routes in this release.
>
> **models/__init__.py**
> Export `RefreshToken` and `UserPreferences` alongside existing model exports.
>
> ### User Stories
>
> - **As a developer**, I run `alembic upgrade head` after pulling Phase 2b and get all three corrections applied; the DB matches the frozen LDM schema exactly.
> - **As a Phase 3 implementer**, I import `ActionType.USER_LOGIN`, `ActionType.USER_PASSWORD_CHANGE`, and `RefreshToken` from `app.models` and use them immediately without hitting naming or schema errors.
>
> ### Success Criteria
>
> - [ ] `alembic upgrade head` applies migrations 008, 009, 010 without error.
> - [ ] `alembic downgrade -3` reverses all three migrations cleanly.
> - [ ] `psql` or Adminer: `audit_log` table has column `audit_id` (not `audit_log_id`); indexes `idx_audit_log_entity_id`, `idx_audit_log_action_type`, and `idx_audit_log_tenant_id` exist.
> - [ ] `psql` or Adminer: `refresh_tokens` table exists with all 7 columns and 4 indexes.
> - [ ] `psql` or Adminer: `user_preferences` table exists with all 12 columns.
> - [ ] `ActionType` enum in `enums.py` uses canonical values; `USER_PASSWORD_CHANGE` is present; old values (e.g. `TENANT_CREATED`, `MEMBER_ADDED`, `PERMISSION_ASSIGNED`) are gone.
> - [ ] `AuditLog.audit_id` field exists (not `audit_log_id`).
> - [ ] `RefreshToken` and `UserPreferences` are importable from `app.models`.
> - [ ] No other models, repos, or API routes are touched.
>
> ### Out of Scope
>
> - Auth API routes (Phase 3).
> - Refresh token business logic (Phase 3).
> - USER_PREFERENCES API (future profile management spec).
> - Any changes to TENANTS, USERS, USER_GROUPS, ROLES, MODULE_PERMISSIONS, or mapping tables.
> - Repository layer for RefreshToken or UserPreferences (Phase 3+ as needed).

---

## 5. Steps 2–7 (Summary)

- **Clarify:** FRD §2.3, §5.0.11, §5.6.2 + LDM AUDIT_LOG, REFRESH_TOKENS, USER_PREFERENCES + existing migration 007.
- **Plan:** Constitution + Spec. Order: migration 008 (fix audit_log) → migration 009 (refresh_tokens) → migration 010 (user_preferences) → ORM updates (AuditLog field, ActionType enum, new models) → __init__ export → test `alembic upgrade head` and downgrade.
- **Tasks:** Spec + Plan. One task per migration file; one task for ORM enum update; one task per new model; one task for __init__ export; one task for verification.
- **Implement:** Tasks + Spec. Run `alembic upgrade head` and confirm in Adminer; run `alembic downgrade -3` and confirm tables are dropped / column renamed back.

---

## 6. Implementation Notes

### Migration 008: Column Rename and Three Indexes

**Column rename:** Alembic's `op.alter_column` does not support column renaming. Use raw SQL:

- Upgrade: `op.execute("ALTER TABLE audit_log RENAME COLUMN audit_log_id TO audit_id")`
- Downgrade: `op.execute("ALTER TABLE audit_log RENAME COLUMN audit_id TO audit_log_id")`

PostgreSQL automatically tracks the renamed column in existing FK constraints; no constraint recreation needed.

**Indexes:** Create exactly three new indexes in upgrade; in downgrade, drop the same three (reverse order: `idx_audit_log_tenant_id`, then `idx_audit_log_action_type`, then `idx_audit_log_entity_id`), then rename the column back to `audit_log_id`.

### Migration 008: Applying When DB Has No Data

If migration 007 has already been applied and you have **no data** to preserve, you can reset the DB so migrations run cleanly: `docker compose down -v` then `docker compose up -d`. Run `alembic upgrade head` again; migration 008 will run on top of 007 and apply the column rename and three indexes. The spec prescribes **one path**: corrective migration 008. Do not edit migration 007; keep spec as source of truth.

### ActionType Enum: No Data Migration Required

Because `action_type` is `VARCHAR(50)` and **zero audit rows exist** in the database (auth/business APIs are Phase 3+), renaming Python enum values does not require a `UPDATE audit_log SET action_type = ...` data migration. If for any reason test data was seeded, it must be cleared or updated manually before running Phase 3.

### RefreshToken: Security Note

The `token_hash` column stores only the SHA-256 digest of the issued opaque refresh token. The plaintext token is returned to the client at login/refresh time and is never persisted. This must be enforced in application code (Phase 3), not the DB schema. The column type `VARCHAR(255)` accommodates a hex-encoded SHA-256 (64 chars) with room to spare.

### UserPreferences: Schema-Frozen, API-Deferred

The table must be created now so the schema matches the frozen LDM. No API routes, no repository, no seed data. When the User Profile Management spec is written, it will simply use this table as-is.

---

## 7. Verification

Run all checks after `docker compose up -d` (stack must be running):

**Schema:**
- [ ] `alembic upgrade head` exits 0; no errors in backend logs.
- [ ] `alembic downgrade -3` exits 0; tables `refresh_tokens` and `user_preferences` are dropped; `audit_log` column reverts to `audit_log_id`.
- [ ] `alembic upgrade head` again exits 0 (idempotent round-trip).
- [ ] In Adminer or psql: `\d audit_log` shows column `audit_id` (not `audit_log_id`).
- [ ] In Adminer or psql: `\di audit_log*` shows `idx_audit_log_entity_id`, `idx_audit_log_action_type`, and `idx_audit_log_tenant_id`.
- [ ] In Adminer or psql: `\d refresh_tokens` shows all 7 columns including `token_hash` and `revoked_at`.
- [ ] In Adminer or psql: `\d user_preferences` shows all 12 columns.

**ORM:**
- [ ] `from app.models.enums import ActionType` → `ActionType.TENANT_CREATE` resolves; `ActionType.TENANT_CREATED` raises `AttributeError` (old value gone).
- [ ] `from app.models.enums import ActionType` → `ActionType.USER_PASSWORD_CHANGE` resolves.
- [ ] `from app.models.enums import ActionType` → `ActionType.GROUP_MEMBER_ADDED` resolves; `ActionType.MEMBER_ADDED` raises `AttributeError`.
- [ ] `from app.models.enums import ActionType` → `ActionType.ROLE_PERMISSION_ASSIGN` resolves; `ActionType.PERMISSION_ASSIGNED` raises `AttributeError`.
- [ ] `from app.models import AuditLog` → `AuditLog.audit_id` exists; `AuditLog.audit_log_id` does not.
- [ ] `from app.models import RefreshToken, UserPreferences` resolves without import errors.

**Regression:**
- [ ] `GET /health` still returns 200.
- [ ] `GET /ready` still returns 200 (DB connectivity unchanged).
- [ ] No existing model imports broken (Tenant, User, UserGroup, Role, etc. import cleanly).

---

## 8. Relationship to Other Phases

| Phase | Relationship |
|-------|-------------|
| **Phase 2** (data layer) | This phase is a direct corrective patch. No Phase 2 files are deleted; only migration 007's output is altered via a new migration. |
| **Phase 3** (auth module) | Depends on this phase being complete. Phase 3 will use `ActionType.USER_LOGIN`, `ActionType.USER_LOGOUT`, `ActionType.USER_PASSWORD_CHANGE`; read/write `RefreshToken`; and write to `audit_log` with `audit_id` as the PK. Running Phase 3 without 2b means broken imports, wrong enum values in audit rows, and missing REFRESH_TOKENS table. |
| **Phase 4** (business APIs) | No direct dependency on 2b beyond what Phase 3 already establishes, but relies on correct ActionType values for all module-level audit events. |
| **Future: User Profile** | Will use the `user_preferences` table created here. No changes to this table's schema will be needed. |
