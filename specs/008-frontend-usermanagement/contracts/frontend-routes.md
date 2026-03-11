# Contract: Frontend Routes and Screens (008)

**Feature**: 008-frontend-usermanagement  
**Spec**: [../spec.md](../spec.md), Constitution Principle XIV  
**Design**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`)

## Route tree

| Route | Screen / layout | Who can see | Primary API / data |
|-------|------------------|-------------|---------------------|
| `/login` | Login page | Unauthenticated | POST /api/v1/auth/login |
| `/platform` | Platform hub (module cards) | All authenticated | GET /api/v1/users/me (for role/cards); optional counts for User Management card |
| `/usermanagement` | Redirect to `/usermanagement/dashboard` or dashboard | System Admin, Tenant Admin only | GET /api/v1/users/me |
| `/usermanagement/dashboard` | User Management dashboard | System Admin, Tenant Admin | GET /api/v1/users/me (name, permissions) |
| `/usermanagement/tenants` | Tenant list | TENANT_VIEW | GET /api/v1/tenants |
| `/usermanagement/tenants/$tenantId` | Tenant detail | TENANT_VIEW | GET /api/v1/tenants/{id} |
| `/usermanagement/users` | User list | USER_VIEW | GET /api/v1/users |
| `/usermanagement/users/$userId` | User detail | USER_VIEW | GET /api/v1/users/{id} |
| `/usermanagement/groups` | User group list | GROUP_VIEW | GET /api/v1/user-groups |
| `/usermanagement/groups/$groupId` | User group detail | GROUP_VIEW | GET /api/v1/user-groups/{id} |
| `/usermanagement/roles` | Role list | ROLE_VIEW | GET /api/v1/roles |
| `/usermanagement/roles/$roleId` | Role detail | ROLE_VIEW | GET /api/v1/roles/{id} |
| `/usermanagement/permissions` | Permission matrix (read-only) | System Admin only (403 otherwise) | GET /api/v1/permissions |
| `/usermanagement/audit-logs` | Audit logs list | TENANT_VIEW (audit) | GET /api/v1/audit-logs |

- **Post-login redirect**: → `/platform` (not `/usermanagement`).
- **Standard User**: Does not see User Management card; does not have access to any `/usermanagement/*` route (redirect to `/platform` or 403).
- **Back to Platform**: From any `/usermanagement/*` → link to `/platform`.

## Platform hub cards

| Card | Visible to | Behaviour |
|------|------------|-----------|
| User Management | System Admin, Tenant Admin | "Manage" → navigate to `/usermanagement/dashboard`; show real metrics (e.g. from API or /users/me). |
| Asset Monitoring | All | "Coming Soon" treatment (grey button + pill/badge per Figma Make). |
| Reports and Analytics | All | "Coming Soon" treatment. |
| Alerts and Notifications | All | "Coming Soon" treatment. |

## User Management shell (sidebar nav)

Nav entries shown only when user has the corresponding permission:

- Dashboard → `/usermanagement/dashboard`
- Tenants → `/usermanagement/tenants` (TENANT_VIEW)
- Users → `/usermanagement/users` (USER_VIEW)
- User Groups → `/usermanagement/groups` (GROUP_VIEW)
- Roles → `/usermanagement/roles` (ROLE_VIEW)
- Permissions → `/usermanagement/permissions` (System Admin only)
- Audit Logs → `/usermanagement/audit-logs` (TENANT_VIEW for audit)

Header: tenant selector (System Admin only; data from GET /api/v1/tenants); user menu (name, email, role label, Sign Out). No "Demo Mode" toggle.

## API contract reference

Backend API contracts: **specs/007-user-management-api/contracts/** (tenants-api.md, users-api.md, user-groups-api.md, roles-api.md, permissions-api.md, audit-logs-api.md). Request/response shapes and error formats (errorCode, message) follow those contracts. UpdatedAt handling: **specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md**.
