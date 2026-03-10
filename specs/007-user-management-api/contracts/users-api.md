# Contract: Users API (007)

**Feature**: 007-user-management-api  
**Base path**: `/api/v1`  
**Spec**: [spec.md](../spec.md), FRD §5.2

## Overview

- **List**: GET /api/v1/users — tenant-scoped (JWT or optional tenantId for System Admin), paginated (response includes totalCount), search (name/email), isActive, optional groupId.
- **Create**: POST /api/v1/users — firstName, lastName, email, password (required; FRD §5.0.5; bcrypt; never in logs/audit), tenantId, groupIds (at least one); email globally unique → 409.
- **Get**: GET /api/v1/users/{userId} — details with groups and derived roles.
- **Update**: PUT /api/v1/users/{userId} — firstName, lastName, groupIds, updatedAt; email immutable; 409 on conflict.
- **Status**: PATCH /api/v1/users/{userId}/status.

Permissions: USER_VIEW, USER_CREATE, USER_UPDATE, USER_STATUS. Audit: USER_CREATE, USER_UPDATE, USER_ACTIVATE, USER_DEACTIVATE, GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED.

---

## GET /api/v1/users

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/users` |
| Auth | Bearer JWT; permission USER_VIEW |
| Scope | When tenantId omitted: JWT tenant. When tenantId provided and caller is System Admin: that tenant’s users. Tenant Admin ignores tenantId. |
| Query | pageNumber, pageSize (max 100), search (optional), isActive (optional), groupId (optional), tenantId (optional; System Admin only) |
| Success | 200 OK; paginated list: items (userId, firstName, lastName, email, isActive, tenantId, createdAt, updatedAt), totalCount, pageNumber, pageSize, totalPages |
| Default sort | CreatedAt DESC |
| Errors | 401; 403 |

---

## POST /api/v1/users

| Aspect | Requirement |
|--------|-------------|
| Method | POST |
| Path | `/api/v1/users` |
| Auth | Bearer JWT; permission USER_CREATE |
| Request body | firstName (required), lastName (optional), email (required), **password** (required; min 8, 1 upper, 1 lower, 1 digit, 1 special per FRD §5.0.5), tenantId (required), groupIds (required, at least one; must belong to same tenant) |
| Success | 201 Created |
| Response | User + tenant + group associations; **no password or hash in response** |
| Validation | Email globally unique (case-insensitive) → 409; groupIds same tenant; password complexity |
| Side effects | Insert users (password hashed with bcrypt); insert tenant_users; insert user_group_users; audit USER_CREATE. **Password/hash must NEVER appear in logs or audit OldValue/NewValue.** |

---

## GET /api/v1/users/{userId}

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/users/{userId}` |
| Auth | Bearer JWT; permission USER_VIEW |
| Scope | User must belong to caller’s tenant (or System Admin). If entity exists but is out of scope → 404 (do not reveal existence). |
| Success | 200 OK; user details + **groups** (assigned) + **derived roles** (read-only) |
| Errors | 404 not found or out-of-scope; 403 |

---

## PUT /api/v1/users/{userId}

| Aspect | Requirement |
|--------|-------------|
| Method | PUT |
| Path | `/api/v1/users/{userId}` |
| Auth | Bearer JWT; permission USER_UPDATE |
| Request body | firstName, lastName, **groupIds** (at least one), **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). **Email must NOT be sent** (immutable). |
| Success | 200 OK |
| Validation | updatedAt match → else 409; groupIds same tenant; at least one group |
| Side effects | Update users; replace user_group_users; audit USER_UPDATE; for each group add/remove audit GROUP_MEMBER_ADDED / GROUP_MEMBER_REMOVED (LDM canonical). |
| Errors | 400 (e.g. no groups); 409 concurrency; 404; 403 |

---

## PATCH /api/v1/users/{userId}/status

| Aspect | Requirement |
|--------|-------------|
| Method | PATCH |
| Path | `/api/v1/users/{userId}/status` |
| Auth | Bearer JWT; permission USER_STATUS |
| Request body | isActive, **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). |
| Success | 200 OK |
| Side effects | Update users.is_active; audit USER_ACTIVATE or USER_DEACTIVATE |
| Errors | 409; 404; 403 |

---

## Error response shape

```json
{
  "errorCode": "USER_DUPLICATE_EMAIL",
  "message": "Email already registered.",
  "details": {}
}
```

Examples: USER_DUPLICATE_EMAIL, USER_CONCURRENCY, USER_GROUP_REQUIRED.
