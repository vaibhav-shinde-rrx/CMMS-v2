# Data Model: User Management REST API (007)

**Feature**: 007-user-management-api  
**Date**: 2026-03-08  
**Source**: [spec.md](./spec.md), [Logical_Data_Model.md](../../ref_docs/Logical_Data_Model.md), [CMMS_User_Management_FRD.md](../../ref_docs/CMMS_User_Management_FRD.md)

## Scope

This feature **does not add new database tables**. It uses existing LDM tables. This document summarizes entities, validation rules, and API-facing semantics for the User Management APIs. ORM models live in `backend/app/models/`; this doc is the single source for validation and relationship rules used by services and contracts.

## Persisted Entities (LDM)

### tenants

| Column | API / validation note |
|--------|------------------------|
| tenant_id | PK; UUID; in path for GET/PUT/PATCH |
| tenant_name | Required on create; max 150; unique case-insensitive; trim; disallow `< > { }` |
| tenant_code | System-generated on create; not in request; returned in create response; immutable |
| description | Optional; text |
| subscription_plan, timezone | Not in API; set by system (e.g. Basic, UTC) |
| primary_contact_name | Required on create; max 150 |
| primary_contact_email | Required on create; valid email; max 150 |
| primary_contact_phone | Required on create; max 30 |
| secondary_contact_* | Optional |
| is_active | Default true; PATCH /status toggles |
| created_at, created_by, updated_at, updated_by | System-managed; updatedAt required in PUT/PATCH for optimistic lock |

**Uniqueness**: tenant_name unique case-insensitive (409 on duplicate).  
**Deactivation**: Block if any active users (via tenant_users), active user_groups, or active roles exist; return 400 with structured details (e.g. activeUserCount, activeGroupCount, activeRoleCount).  
**GET by id**: Return 404 when tenant does not exist or is out of caller’s scope (do not reveal existence with 403).

---

### users

| Column | API / validation note |
|--------|------------------------|
| user_id | PK; in path for GET/PUT/PATCH |
| email | Required on create; globally unique case-insensitive; immutable on update; never in audit OldValue/NewValue with password |
| password_hash, password_salt | Set on create from plaintext password (bcrypt); never in request (except create body), response, logs, or audit |
| first_name | Required on create; max 100 |
| last_name | Optional; max 100 |
| tenant_id | From JWT for scope; create user requires tenantId + at least one groupId |
| is_active | PATCH /status |
| created_at, updated_at, created_by, updated_by | System-managed; updatedAt required for PUT/PATCH |

**Create**: Also insert tenant_users (tenantId, userId) and user_group_users (for each groupId).  
**Update**: email immutable; groupIds replace user_group_users (audit GROUP_MEMBER_ADDED / GROUP_MEMBER_REMOVED).  
**Get details**: Return user + assigned groups + derived roles (read-only). Return 404 when user is out of scope (do not reveal with 403).  
**List**: Optional query param tenantId for System Admin; Tenant Admin ignores tenantId. Response includes totalCount.

---

### user_groups

| Column | API / validation note |
|--------|------------------------|
| user_group_id | PK; in path |
| tenant_id | From JWT scope; required |
| group_name | Required; max 150; unique per (tenant_id, group_name) case-insensitive → 409 |
| description | Optional |
| is_active | PATCH /status; deactivation only if no active user_group_users → 400 |
| created_at, updated_at, created_by, updated_by | System-managed; updatedAt for PUT/PATCH |

**Relations**: group_roles (many); user_group_users (many). Details include roles and user count. **List**: Optional tenantId for System Admin; response includes totalCount. **GET by id**: 404 when out of scope. **Deactivation**: 400 with details (e.g. activeUserCount) if active users in group.

---

### roles

| Column | API / validation note |
|--------|------------------------|
| role_id | PK; in path |
| tenant_id | From JWT scope |
| role_name | Required; max 150; unique per (tenant_id, role_name) → 409 |
| description | Optional |
| is_active | PATCH /status; deactivation only if no active group_roles → 400 |
| created_at, updated_at, created_by, updated_by | System-managed; updatedAt for PUT/PATCH |

**Create/Update**: permissionIds → role_module_permissions; at least one permission required; invalid or inactive permissionId → 400.  
**Details**: Return permissions and group count. **List**: Optional tenantId for System Admin; response includes totalCount. **GET by id**: 404 when out of scope. **Deactivation**: 400 with details (e.g. activeGroupCount) if active GROUP_ROLES exist.

---

### module_permissions

| Column | API / validation note |
|--------|------------------------|
| module_permission_id | PK |
| module_name, permission_name, permission_key | Read-only in this spec |
| description, is_active | Read-only list only; no create/update/delete in 007 |

**Access**: GET list only; System Admin (is_system_user = true) only → 403 for others.

---

### Mapping Tables (used by services, not exposed as top-level resources)

- **tenant_users**: Links user to tenant; created on user create when tenantId + user provided.
- **user_group_users**: Links user to user group; create/update user sets groupIds; audit GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED.
- **group_roles**: Links user_group to role; create/update group sets roleIds.
- **role_module_permissions**: Links role to module_permission; create/update role sets permissionIds; at least one required; invalid/inactive permissionId → 400.

---

### audit_log

| Column | Use |
|--------|-----|
| action_type | LDM canonical only: TENANT_CREATE, TENANT_UPDATE, TENANT_ACTIVATE, TENANT_DEACTIVATE; USER_CREATE, USER_UPDATE, USER_ACTIVATE, USER_DEACTIVATE, GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED; GROUP_CREATE, GROUP_UPDATE, GROUP_ACTIVATE, GROUP_DEACTIVATE; ROLE_CREATE, ROLE_UPDATE, ROLE_ACTIVATE, ROLE_DEACTIVATE, ROLE_PERMISSION_ASSIGN, ROLE_PERMISSION_REMOVE |
| entity_name | TENANT, USER, USER_GROUP, ROLE, etc. |
| entity_id | UUID of affected entity |
| old_value, new_value | JSON; must NOT contain password or hash |
| changed_at, changed_by | Required; changed_by = JWT user_id |
| tenant_id | Set where applicable |

---

## Permission Keys (enforced at API)

| Resource | View | Create | Update | Status |
|----------|------|--------|--------|--------|
| Tenant | TENANT_VIEW | TENANT_CREATE | TENANT_UPDATE | TENANT_STATUS |
| User | USER_VIEW | USER_CREATE | USER_UPDATE | USER_STATUS |
| User Group | GROUP_VIEW | GROUP_CREATE | GROUP_UPDATE | GROUP_STATUS |
| Role | ROLE_VIEW | ROLE_CREATE | ROLE_UPDATE | ROLE_STATUS |
| Permissions | — | — | — | — (GET list: System Admin only, no key) |

---

## Derived Data (not stored; computed for response)

- **User “derived roles”**: From user → user_group_users → group_roles → roles (active only); returned in GET /users/{userId}.
- **Group “user count”**: Count of user_group_users (optionally only active) for GET /user-groups/{groupId}.
- **Role “group count”**: Count of group_roles for GET /roles/{roleId}.
