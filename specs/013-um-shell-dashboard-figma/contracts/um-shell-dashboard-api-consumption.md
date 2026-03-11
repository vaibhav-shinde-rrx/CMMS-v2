# Contract: UM Shell and Dashboard — API Consumption (013)

**Feature**: 013-um-shell-dashboard-figma  
**Consumer**: Frontend (User Management shell and dashboard page)  
**Spec**: [spec.md](../spec.md), [plan.md](../plan.md)

The shell and dashboard consume **only existing** backend APIs. No new endpoints. All calls MUST go through the **generated API client** (`frontend/src/client/`).

---

## Shell

| Purpose | Method | Path | Notes |
|---------|--------|------|-------|
| User identity, permissions, role | GET | /api/v1/users/me | AuthContext; used for user menu (name, email, role label), nav visibility, tenant selector visibility (System Admin). |
| Tenant list for selector | GET | /api/v1/tenants | System Admin only; pagination (e.g. pageSize=100, pageNumber=1) to populate dropdown. Selected tenant stored in TenantScopeContext for session. |

**Contract details**: `specs/007-user-management-api/contracts/users-api.md` (or current-user shape), `specs/007-user-management-api/contracts/tenants-api.md`. Request/response shapes and pagination follow those contracts.

---

## Dashboard page

| Purpose | Method | Path | Notes |
|---------|--------|------|-------|
| User name, permissions | GET | /api/v1/users/me | Already used by shell; dashboard may reuse for greeting or permission list. |
| Recent activity (if in design) | GET | /api/v1/audit-logs | Last N entries; pagination. Tenant-scoped for Tenant Admin; use selectedTenantId from TenantScopeContext when applicable. |
| Tenant overview (if in design) | GET | /api/v1/tenants | Counts or list summary; tenant list. Optional query params per tenants-api. |
| System health (if in design) | GET | /health or project health endpoint | If the project exposes a health endpoint; otherwise placeholder or empty state for that section. |

**Contract details**:  
- Audit: `specs/007-user-management-api/contracts/audit-logs-api.md`  
- Tenants: `specs/007-user-management-api/contracts/tenants-api.md`  
- Health: project-specific (e.g. backend health route); not part of 007.

Dashboard sections are defined by the Figma Make design. Data for each section MUST come from the above or other **existing** APIs only. Sections without a backend equivalent show placeholder or empty state (FR-010). Loading: per-widget placeholder/skeleton; error: inline error or empty state for that section (FR-011).

---

## Request/response and errors

- **updatedAt / null**: For any future use of update/status in this feature, follow `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`. Shell and dashboard are read-only consumers in 013; no create/update/status calls required for shell or dashboard page.
- **Errors**: 401 → redirect to login (existing auth flow). 403 → hide or show forbidden state. For dashboard widgets: on 4xx/5xx, show inline error or empty state for that widget; do not block the rest of the page.

---

## Out of scope for 013

- Login, platform hub, entity screens (tenants, users, groups, roles, permissions, audit logs) — no change to their API usage.
- New backend endpoints (e.g. dashboard summary, notifications) — none.
