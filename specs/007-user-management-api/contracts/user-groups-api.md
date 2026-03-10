# Contract: User Groups API (007)

**Feature**: 007-user-management-api  
**Base path**: `/api/v1`  
**Spec**: [spec.md](../spec.md), FRD §5.3

## Overview

- **List**: GET /api/v1/user-groups — tenant-scoped (JWT or optional tenantId for System Admin), paginated (totalCount), search, isActive.
- **Create**: POST /api/v1/user-groups — groupName, description, optional roleIds; groupName unique per tenant → 409.
- **Get**: GET /api/v1/user-groups/{groupId} — details with roles and user count.
- **Update**: PUT /api/v1/user-groups/{groupId} — groupName, description, roleIds, updatedAt; 409 on conflict.
- **Status**: PATCH /api/v1/user-groups/{groupId}/status — deactivate only if no active users in group → 400 else.

Permissions: GROUP_VIEW, GROUP_CREATE, GROUP_UPDATE, GROUP_STATUS. Audit: GROUP_CREATE, GROUP_UPDATE, GROUP_ACTIVATE, GROUP_DEACTIVATE, GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED.

---

## GET /api/v1/user-groups

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/user-groups` |
| Auth | Bearer JWT; permission GROUP_VIEW |
| Scope | Tenant from JWT |
| Query | pageNumber, pageSize (max 100), search (optional), isActive (optional), tenantId (optional; System Admin only) |
| Success | 200 OK; paginated list: items, totalCount, pageNumber, pageSize, totalPages |
| Default sort | CreatedAt DESC |
| Errors | 401; 403 |

---

## POST /api/v1/user-groups

| Aspect | Requirement |
|--------|-------------|
| Method | POST |
| Path | `/api/v1/user-groups` |
| Auth | Bearer JWT; permission GROUP_CREATE |
| Request body | groupName (required, max 150), description (optional), roleIds (optional; must belong to same tenant) |
| Success | 201 Created |
| Validation | groupName unique per (tenant_id, group_name) case-insensitive → 409 |
| Side effects | Insert user_groups; insert group_roles if roleIds provided; audit GROUP_CREATE |
| Errors | 400; 409 duplicate name; 403 |

---

## GET /api/v1/user-groups/{groupId}

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/user-groups/{groupId}` |
| Auth | Bearer JWT; permission GROUP_VIEW |
| Success | 200 OK; group details + **roles** (assigned) + **userCount** (derived) |
| Errors | 404 not found or out-of-scope (do not reveal existence); 403 |

---

## PUT /api/v1/user-groups/{groupId}

| Aspect | Requirement |
|--------|-------------|
| Method | PUT |
| Path | `/api/v1/user-groups/{groupId}` |
| Auth | Bearer JWT; permission GROUP_UPDATE |
| Request body | groupName, description, roleIds, **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). |
| Success | 200 OK |
| Validation | updatedAt match → 409; groupName unique per tenant; roleIds same tenant |
| Side effects | Update user_groups; replace group_roles; audit GROUP_UPDATE |
| Errors | 409; 404; 403 |

---

## PATCH /api/v1/user-groups/{groupId}/status

| Aspect | Requirement |
|--------|-------------|
| Method | PATCH |
| Path | `/api/v1/user-groups/{groupId}/status` |
| Auth | Bearer JWT; permission GROUP_STATUS |
| Request body | isActive, **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). |
| Business rule | Deactivation allowed only if **no active users** in group (no active user_group_users). If any → 400 with structured details (e.g. activeUserCount). |
| Success | 200 OK |
| Side effects | Update user_groups.is_active; audit GROUP_ACTIVATE or GROUP_DEACTIVATE |
| Errors | 400 dependencies; 409; 404; 403 |

---

## Error response shape

```json
{
  "errorCode": "GROUP_DUPLICATE_NAME",
  "message": "Group name already exists in this tenant.",
  "details": {}
}
```

Examples: GROUP_DUPLICATE_NAME, GROUP_DEACTIVATE_DEPENDENCIES, GROUP_CONCURRENCY.
