# Data Model (Frontend): 008-frontend-usermanagement

**Feature**: CMMS User Management Frontend  
**Spec**: [spec.md](./spec.md)  
**Backend**: Entities and APIs from 007-user-management-api; LDM in `ref_docs/Logical_Data_Model.md`, `ref_docs/Logical+Data+Model 1.pdf`.

The frontend does not own persistence. This document describes (1) **client-side state and API-consumed data** and (2) **route/screen mapping** used for implementation.

---

## 1. Session and current user (auth)

| Concept | Source | Purpose |
|--------|--------|--------|
| **Access token** | POST /api/v1/auth/login response (`access_token`) | Stored in memory; attached as Bearer to API client. |
| **Current user** | GET /api/v1/users/me | Identity: name, email, tenant_id, is_system_user, **permissions** (effective permission keys), etc. |
| **Role label** | Derived from backend (is_system_user + permissions) | Display in shell user menu (e.g. "System Admin", "Tenant Admin", "User"). |

No mock user DB; no demo credentials in delivered app.

---

## 2. Platform hub state

| Concept | Source | Purpose |
|--------|--------|--------|
| **Module cards visibility** | Current user permissions + role | User Management card only for System Admin and Tenant Admin; Asset Monitoring, Reports and Analytics, Alerts and Notifications shown with "Coming Soon" to all. |
| **User Management metrics** (optional) | Aggregates from 007 APIs or /users/me | e.g. Total Users, Active Tenants, Roles, Groups on the User Management card for admins. |

---

## 3. User Management module – selected tenant (System Admin)

| Concept | Source | Purpose |
|--------|--------|--------|
| **Selected tenant ID** | User choice in header dropdown | List APIs (tenants, users, groups, roles) for System Admin may accept optional `tenantId`; when set, scope list to that tenant. |
| **Tenant list** | GET /api/v1/tenants | Populate tenant selector (System Admin only). |

---

## 4. Entities from 007 APIs (read/write)

Payload shapes and field names follow **specs/007-user-management-api/contracts/** and LDM. Key points:

| Entity | List API | Create | Update | Status | Notes |
|--------|----------|--------|--------|--------|-------|
| **Tenant** | GET /api/v1/tenants | POST /api/v1/tenants | PUT /api/v1/tenants/{id} | PATCH .../status | updatedAt in body (or null). |
| **User** | GET /api/v1/users | POST /api/v1/users | PUT /api/v1/users/{id} | PATCH .../status | updatedAt; groupIds; email immutable. |
| **User Group** | GET /api/v1/user-groups | POST /api/v1/user-groups | PUT /api/v1/user-groups/{id} | PATCH .../status | updatedAt. |
| **Role** | GET /api/v1/roles | POST /api/v1/roles | PUT /api/v1/roles/{id} | PATCH .../status | updatedAt; permissionIds (deduplicated). |
| **Permission** | GET /api/v1/permissions | — | — | — | Read-only; System Admin only. |
| **Audit log** | GET /api/v1/audit-logs | — | — | — | Filters: entityName, entityId, actionType, changedBy, startDate, endDate, tenantId (System Admin). |

**Optimistic locking**: On PUT and PATCH status, send `updatedAt` from the last GET for that entity, or **null** if the entity was never updated (per `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`).

---

## 5. Error payloads (API)

Structured errors (400, 403, 409) return body with at least:

- **errorCode**: string (e.g. `AUTH_INVALID_CREDENTIALS`, `CONFLICT`)
- **message**: string (user-facing or developer message)

Frontend MUST display these in UI (e.g. ErrorBanner or toast) per spec FR-014, FR-015.

---

## 6. Route and screen map

See [contracts/frontend-routes.md](./contracts/frontend-routes.md) for the full route tree, permission per route, and API used per screen.
