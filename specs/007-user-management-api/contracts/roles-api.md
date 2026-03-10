# Contract: Roles API (007)

**Feature**: 007-user-management-api  
**Base path**: `/api/v1`  
**Spec**: [spec.md](../spec.md), FRD §5.4

## Overview

- **List**: GET /api/v1/roles — tenant-scoped (JWT or optional tenantId for System Admin), paginated (totalCount), search, isActive.
- **Create**: POST /api/v1/roles — roleName, description, permissionIds (at least one); roleName unique per tenant; invalid/inactive permissionId → 400; 409 duplicate name.
- **Get**: GET /api/v1/roles/{roleId} — details with permissions and group count.
- **Update**: PUT /api/v1/roles/{roleId} — roleName, description, permissionIds (at least one), updatedAt; 409 on conflict.
- **Status**: PATCH /api/v1/roles/{roleId}/status — deactivate only if no active GROUP_ROLES → 400 else.

Permissions: ROLE_VIEW, ROLE_CREATE, ROLE_UPDATE, ROLE_STATUS. Audit: ROLE_CREATE, ROLE_UPDATE, ROLE_ACTIVATE, ROLE_DEACTIVATE, ROLE_PERMISSION_ASSIGN, ROLE_PERMISSION_REMOVE.

---

## GET /api/v1/roles

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/roles` |
| Auth | Bearer JWT; permission ROLE_VIEW |
| Scope | Tenant from JWT |
| Query | pageNumber, pageSize (max 100), search (optional), isActive (optional), tenantId (optional; System Admin only) |
| Success | 200 OK; paginated list: items, totalCount, pageNumber, pageSize, totalPages |
| Default sort | CreatedAt DESC |
| Errors | 401; 403 |

---

## POST /api/v1/roles

| Aspect | Requirement |
|--------|-------------|
| Method | POST |
| Path | `/api/v1/roles` |
| Auth | Bearer JWT; permission ROLE_CREATE |
| Request body | roleName (required, max 150), description (optional), **permissionIds** (required, **at least one**; must exist in module_permissions and be active) |
| Success | 201 Created |
| Validation | roleName unique per (tenant_id, role_name) → 409; invalid or inactive permissionId → 400 |
| Side effects | Insert roles; insert role_module_permissions; audit ROLE_CREATE (and ROLE_PERMISSION_ASSIGN as needed) |
| Errors | 400 invalid permission; 409 duplicate name; 403 |

---

## GET /api/v1/roles/{roleId}

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/roles/{roleId}` |
| Auth | Bearer JWT; permission ROLE_VIEW |
| Success | 200 OK; role details + **permissions** (assigned) + **groupCount** (derived) |
| Errors | 404 not found or out-of-scope (do not reveal existence); 403 |

---

## PUT /api/v1/roles/{roleId}

| Aspect | Requirement |
|--------|-------------|
| Method | PUT |
| Path | `/api/v1/roles/{roleId}` |
| Auth | Bearer JWT; permission ROLE_UPDATE |
| Request body | roleName, description, **permissionIds** (at least one; must exist and be active; duplicate permissionIds are allowed and deduplicated), **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). |
| Success | 200 OK |
| Validation | updatedAt match → 409; duplicate roleName → 409; invalid/inactive permissionId → 400 |
| Side effects | Update roles; replace role_module_permissions; audit ROLE_UPDATE, ROLE_PERMISSION_ASSIGN, ROLE_PERMISSION_REMOVE as applicable |
| Errors | 400; 409; 404; 403 |

---

## PATCH /api/v1/roles/{roleId}/status

| Aspect | Requirement |
|--------|-------------|
| Method | PATCH |
| Path | `/api/v1/roles/{roleId}/status` |
| Auth | Bearer JWT; permission ROLE_STATUS |
| Request body | isActive, **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). |
| Business rule | Deactivation allowed only if **no active group_roles** for this role. **"Active groups"** means groups with **IsActive = true** (per LDM). If any → 400 with structured details (e.g. activeGroupCount). |
| Success | 200 OK |
| Side effects | Update roles.is_active; audit ROLE_ACTIVATE or ROLE_DEACTIVATE |
| Errors | 400 dependencies; 409; 404; 403 |

---

## Error response shape

```json
{
  "errorCode": "ROLE_INVALID_PERMISSION",
  "message": "One or more permission IDs are invalid or inactive.",
  "details": {}
}
```

Examples: ROLE_DUPLICATE_NAME, ROLE_INVALID_PERMISSION, ROLE_DEACTIVATE_DEPENDENCIES, ROLE_CONCURRENCY.
