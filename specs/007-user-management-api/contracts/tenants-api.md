# Contract: Tenants API (007)

**Feature**: 007-user-management-api  
**Base path**: `/api/v1`  
**Spec**: [spec.md](../spec.md), FRD §5.1

## Overview

- **List**: GET /api/v1/tenants — paginated; search by TenantName; isActive (omit = active only).
- **Create**: POST /api/v1/tenants — body: tenantName, description, primary contact, optional secondary contact; TenantCode system-generated, returned in response.
- **Get**: GET /api/v1/tenants/{tenantId}.
- **Update**: PUT /api/v1/tenants/{tenantId} — tenantName, description, contact fields, updatedAt (optimistic lock); TenantCode immutable.
- **Status**: PATCH /api/v1/tenants/{tenantId}/status — isActive, updatedAt; 400 if dependencies (active users, groups, roles).

Permissions: TENANT_VIEW, TENANT_CREATE, TENANT_UPDATE, TENANT_STATUS. Audit: TENANT_CREATE, TENANT_UPDATE, TENANT_ACTIVATE, TENANT_DEACTIVATE.

---

## GET /api/v1/tenants

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/tenants` |
| Auth | Bearer JWT; permission TENANT_VIEW |
| Query | pageNumber (required), pageSize (required, max 100), search (optional, TenantName), isActive (optional; omitted = only active per §5.1.3) |
| Success | 200 OK |
| Response | Paginated list: items (tenantId, tenantName, tenantCode, description, primaryContactName, primaryContactEmail, primaryContactPhone, secondaryContact*, isActive, createdAt, updatedAt, createdBy, updatedBy), totalCount, pageNumber, pageSize, totalPages |
| Default sort | CreatedAt DESC |
| Errors | 401 invalid/missing token; 403 missing TENANT_VIEW |

---

## POST /api/v1/tenants

| Aspect | Requirement |
|--------|-------------|
| Method | POST |
| Path | `/api/v1/tenants` |
| Auth | Bearer JWT; permission TENANT_CREATE |
| Request body | tenantName (required, max 150), description (optional), primaryContactName (required), primaryContactEmail (required), primaryContactPhone (required), secondaryContactName, secondaryContactEmail, secondaryContactPhone (optional). Do NOT send tenantCode. |
| Success | 201 Created |
| Response body | Full tenant including **tenantCode** (system-generated); tenantId, tenantName, tenantCode, description, contacts, isActive, createdAt, createdBy |
| Validation | TenantName trim; disallow `< > { }`; email format for contact emails; duplicate tenantName (case-insensitive) → 409 |
| Errors | 400 validation; 409 duplicate name; 403 |
| Side effects | Insert tenants; CreatedBy from JWT; audit TENANT_CREATE |

---

## GET /api/v1/tenants/{tenantId}

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/tenants/{tenantId}` |
| Auth | Bearer JWT; permission TENANT_VIEW |
| Success | 200 OK; full tenant details |
| Errors | 404 not found or out-of-scope (do not reveal existence with 403); 403 permission |

---

## PUT /api/v1/tenants/{tenantId}

| Aspect | Requirement |
|--------|-------------|
| Method | PUT |
| Path | `/api/v1/tenants/{tenantId}` |
| Auth | Bearer JWT; permission TENANT_UPDATE |
| Request body | tenantName, description, primaryContactName, primaryContactEmail, primaryContactPhone, secondaryContact* (all optional on update), **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). TenantCode must NOT be sent or changed. |
| Success | 200 OK; full tenant (tenantCode unchanged) |
| Validation | updatedAt must match current row; else 409. Duplicate tenantName → 409. |
| Errors | 400 validation; 404; 409 concurrency/duplicate; 403 |
| Side effects | Update tenants; UpdatedBy from JWT; audit TENANT_UPDATE |

---

## PATCH /api/v1/tenants/{tenantId}/status

| Aspect | Requirement |
|--------|-------------|
| Method | PATCH |
| Path | `/api/v1/tenants/{tenantId}/status` |
| Auth | Bearer JWT; permission TENANT_STATUS |
| Request body | isActive (boolean), **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). |
| Success | 200 OK |
| Business rule | Deactivation allowed only if no active users (via tenant_users), no active user_groups, no active roles for this tenant. If any exist → 400 with structured details (e.g. activeUserCount, activeGroupCount, activeRoleCount). |
| Errors | 400 dependencies; 409 concurrency; 404; 403 |
| Side effects | Update tenants.is_active; audit TENANT_ACTIVATE or TENANT_DEACTIVATE |

---

## Error response shape (all endpoints)

```json
{
  "errorCode": "TENANT_DUPLICATE_NAME",
  "message": "Tenant name already exists.",
  "details": {}
}
```

Examples: TENANT_DUPLICATE_NAME, TENANT_CONCURRENCY, TENANT_DEACTIVATE_DEPENDENCIES.
