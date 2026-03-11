# Contract: Platform Hub — API Consumption

**Feature**: 011-platform-hub-figma  
**Spec**: [spec.md](../spec.md), [plan.md](../plan.md)

The platform hub page does **not** define new API endpoints. It **consumes** existing 007 User Management APIs. This document records which contracts apply and how the hub uses them.

---

## APIs consumed

| Purpose           | API / source              | Contract reference |
|------------------|---------------------------|---------------------|
| Greeting (name)  | GET /api/v1/users/me      | [users-api.md](../../007-user-management-api/contracts/users-api.md) (or project’s users/me contract) |
| Permission check| AuthContext / users/me   | Same; permissions or roles determine User Management card content |
| Tenant count     | GET /api/v1/tenants      | [tenants-api.md](../../007-user-management-api/contracts/tenants-api.md) — use totalCount from list response (e.g. pageSize=1, pageNumber=1) or as implemented |
| User count       | GET /api/v1/users        | [users-api.md](../../007-user-management-api/contracts/users-api.md) — totalCount from list |
| Group count      | GET /api/v1/user-groups  | [user-groups-api.md](../../007-user-management-api/contracts/user-groups-api.md) — totalCount from list |
| Role count       | GET /api/v1/roles        | [roles-api.md](../../007-user-management-api/contracts/roles-api.md) — totalCount from list |

**Implementation choice**: The spec does not mandate which of the above to call for the User Management card and quick stats row; the implementation may use users/me summary (if available), list totalCounts, or a mix. All request/response shapes and conventions (e.g. updatedAt null for PUT/PATCH) follow:

- **Contract updates**: [contract-updates.md](../../007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md)

---

## Auth and scope

- All requests require **Bearer JWT** (existing auth context).
- **Tenant scope**: For tenant-scoped list APIs, the backend uses the JWT tenant (or optional tenantId for System Admin) per 007 contracts. The hub does not send tenantId unless the app already does for list calls; otherwise rely on backend default.

---

## Navigation

- **User Management entry**: Link from the User Management card (when permitted) to the existing User Management dashboard route (e.g. `/usermanagement/dashboard` or equivalent per project). No new route defined here.

---

## References

- **007 contracts**: `specs/007-user-management-api/contracts/`
- **Request schema updates**: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`
- **FRD**: `ref_docs/frd + ldm/CMMS_User_Management_FRD.md` (role-based visibility)
