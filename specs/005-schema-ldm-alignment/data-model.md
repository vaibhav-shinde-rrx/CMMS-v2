# Data Model: Phase 2 Schema and ORM Alignment

**Feature**: 005-schema-ldm-alignment  
**Source of truth**: LDM (`ref_docs/Logical_Data_Model.md`), FRD §2.3, §5.0.10, §5.0.11, §5.6.

This document describes only the **deltas and new entities** for this feature. Existing tables (users, tenants, user_groups, roles, module_permissions, tenant_users, user_group_users, group_roles, role_module_permissions) are unchanged.

**Timestamp columns**: Follow existing migrations 001–007: use `sa.DateTime()` (no `timezone=True`), `server_default=sa.func.now()` for NOT NULL insert-time columns (e.g. created_at), and `sa.DateTime(), nullable=True` for optional timestamps (updated_at, revoked_at). See research.md §4.

---

## 1. audit_log (corrections — Migration 008)

**Table name**: `audit_log` (unchanged).

### Change 1: Primary key column rename

| Before (007)   | After (008)   |
|----------------|---------------|
| `audit_log_id` | `audit_id`    |

- **Constraint**: Primary key; UUID.
- **Downgrade**: Rename column back to `audit_log_id`.

### Change 2: New indexes (add exactly three)

| LDM name        | Implementation name (PostgreSQL)   | Column(s)    |
|-----------------|------------------------------------|-------------|
| IDX_EntityId    | `idx_audit_log_entity_id`          | entity_id   |
| IDX_ActionType  | `idx_audit_log_action_type`         | action_type |
| IDX_TenantId    | `idx_audit_log_tenant_id`           | tenant_id   |

Existing indexes from 007 (unchanged): `idx_audit_log_entity_name_entity_id`, `idx_audit_log_entity_name`, `idx_audit_log_changed_at`, `idx_audit_log_changed_by`.

**Downgrade**: Drop the three indexes above only.

### Full column list (after 008)

| Column      | Type         | Constraints                          |
|-------------|--------------|--------------------------------------|
| audit_id    | UUID         | PK (renamed from audit_log_id)       |
| action_type | VARCHAR(50)  | NOT NULL                             |
| entity_name | VARCHAR(100) | NOT NULL                             |
| entity_id   | UUID         | NOT NULL                             |
| old_value   | JSONB        | NULL                                 |
| new_value   | JSONB        | NULL                                 |
| changed_at  | TIMESTAMP    | NOT NULL, server default now()       |
| changed_by  | UUID         | NOT NULL, FK → users.user_id         |
| tenant_id   | UUID         | NULL, FK → tenants.tenant_id         |

---

## 2. refresh_tokens (new — Migration 009)

**Table name**: `refresh_tokens`.

| Column          | Type         | Constraints                          |
|-----------------|--------------|--------------------------------------|
| refresh_token_id| UUID         | PK                                   |
| user_id         | UUID         | NOT NULL, FK → users.user_id         |
| token_hash      | VARCHAR(255) | NOT NULL (SHA-256 hash, never plaintext) |
| expires_at      | TIMESTAMP    | NOT NULL (UTC)                       |
| is_revoked      | BOOLEAN      | NOT NULL DEFAULT FALSE               |
| created_at      | TIMESTAMP    | NOT NULL (UTC)                       |
| revoked_at      | TIMESTAMP    | NULL until revoked                   |

**Indexes**

| LDM name          | Implementation name                 | Column(s)       |
|-------------------|-------------------------------------|-----------------|
| PK_RefreshTokenId | (primary key)                      | refresh_token_id|
| IDX_UserId        | idx_refresh_tokens_user_id          | user_id         |
| IDX_TokenHash     | idx_refresh_tokens_token_hash       | token_hash      |
| IDX_IsRevoked     | idx_refresh_tokens_is_revoked       | is_revoked      |
| IDX_ExpiresAt     | idx_refresh_tokens_expires_at       | expires_at      |

**Validation**: token_hash must never contain the plaintext token; application code (Phase 3) must store only the hash.

---

## 3. user_preferences (new — Migration 010)

**Table name**: `user_preferences`.

| Column                       | Type         | Constraints                |
|-----------------------------|--------------|----------------------------|
| user_id                     | UUID         | PK, FK → users.user_id     |
| email_notifications_enabled | BOOLEAN      | NOT NULL DEFAULT TRUE      |
| sms_notifications_enabled   | BOOLEAN      | NOT NULL DEFAULT FALSE     |
| timezone                    | VARCHAR(100) | NOT NULL DEFAULT 'UTC'     |
| temperature_unit            | VARCHAR(10)  | NOT NULL DEFAULT 'C'       |
| vibration_unit              | VARCHAR(20)  | NOT NULL DEFAULT 'mm/s'    |
| pressure_unit               | VARCHAR(20)  | NOT NULL DEFAULT 'bar'     |
| volume_unit                 | VARCHAR(20)  | NOT NULL DEFAULT 'L'       |
| created_at                  | TIMESTAMP    | NOT NULL                   |
| created_by                  | UUID         | FK → users.user_id         |
| updated_at                  | TIMESTAMP    | NULL                       |
| updated_by                  | UUID         | FK → users.user_id         |

**Indexes**: None beyond the primary key (one row per user).

**Scope**: Schema only; no API or business logic in this release (FRD §2.3).

---

## 4. ActionType — canonical enum (ORM only, no migration)

The `action_type` column remains `VARCHAR(50)`. The application enum in `backend/app/models/enums.py` must use the following canonical string values. Replace all existing ActionType members with these; add `USER_PASSWORD_CHANGE`.

| Event / category           | Canonical value (string)   |
|----------------------------|----------------------------|
| Tenant creation            | TENANT_CREATE              |
| Tenant update              | TENANT_UPDATE              |
| Tenant activation          | TENANT_ACTIVATE            |
| Tenant deactivation        | TENANT_DEACTIVATE          |
| User creation              | USER_CREATE                |
| User update                | USER_UPDATE                |
| User activation            | USER_ACTIVATE              |
| User deactivation          | USER_DEACTIVATE             |
| User login                 | USER_LOGIN                 |
| User logout                | USER_LOGOUT                |
| User password change       | USER_PASSWORD_CHANGE       |
| User group creation        | GROUP_CREATE               |
| User group update          | GROUP_UPDATE               |
| User group activation      | GROUP_ACTIVATE             |
| User group deactivation    | GROUP_DEACTIVATE           |
| User added to group        | GROUP_MEMBER_ADDED         |
| User removed from group    | GROUP_MEMBER_REMOVED       |
| Role creation              | ROLE_CREATE                |
| Role update                | ROLE_UPDATE                |
| Role activation            | ROLE_ACTIVATE              |
| Role deactivation          | ROLE_DEACTIVATE            |
| Permission assigned to role| ROLE_PERMISSION_ASSIGN     |
| Permission removed from role | ROLE_PERMISSION_REMOVE   |
| Permission creation         | PERMISSION_CREATE          |
| Permission update           | PERMISSION_UPDATE          |
| Permission activation      | PERMISSION_ACTIVATE        |
| Permission deactivation     | PERMISSION_DEACTIVATE      |

**Old → canonical mapping** (for implementation): TENANT_CREATED→TENANT_CREATE, TENANT_UPDATED→TENANT_UPDATE, TENANT_ACTIVATED→TENANT_ACTIVATE, TENANT_DEACTIVATED→TENANT_DEACTIVATE; USER_CREATED→USER_CREATE, USER_UPDATED→USER_UPDATE, USER_ACTIVATED→USER_ACTIVATE, USER_DEACTIVATED→USER_DEACTIVATE; USER_GROUP_*→GROUP_*; MEMBER_ADDED→GROUP_MEMBER_ADDED, MEMBER_REMOVED→GROUP_MEMBER_REMOVED; ROLE_CREATED→ROLE_CREATE, etc.; PERMISSION_ASSIGNED→ROLE_PERMISSION_ASSIGN, PERMISSION_REVOKED→ROLE_PERMISSION_REMOVE. Add USER_PASSWORD_CHANGE (no old value).

---

## 5. ORM model changes summary

| File / location              | Change                                                                 |
|-----------------------------|-------------------------------------------------------------------------|
| `backend/app/models/audit_log.py` | Rename field `audit_log_id` → `audit_id`; `__tablename__` remains `audit_log`. |
| `backend/app/models/enums.py`     | Replace ActionType enum body with canonical values; add USER_PASSWORD_CHANGE. |
| `backend/app/models/refresh_token.py`  | **New**. SQLModel table=True, __tablename__="refresh_tokens". Fields match table; docstring: token_hash is SHA-256, never plaintext. |
| `backend/app/models/user_preferences.py` | **New**. SQLModel table=True, __tablename__="user_preferences". Fields match table; docstring: schema frozen, no API in this release. |
| `backend/app/models/__init__.py`  | Export `RefreshToken`, `UserPreferences` in `__all__` and imports.     |
