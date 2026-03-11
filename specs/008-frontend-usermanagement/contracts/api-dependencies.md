# Contract: API Dependencies (008)

**Feature**: 008-frontend-usermanagement  
**Consumer**: Frontend (generated client in `frontend/src/client/`)

The frontend consumes the following backend APIs. All MUST be called via the **generated API client** (from backend OpenAPI schema). No hand-written wrappers for these endpoints.

## Auth (006)

| Method | Path | Used for |
|--------|------|----------|
| POST | /api/v1/auth/login | Login form submit; store access_token; attach Bearer to client. |
| POST | /api/v1/auth/logout | Sign Out (optional body: refresh_token); clear token. |
| GET | /api/v1/users/me | Current user identity and effective permissions; role label derivation; nav and card visibility. |

## User Management (007)

| Method | Path | Used for |
|--------|------|----------|
| GET | /api/v1/tenants | Tenant list (platform hub dropdown; Tenant list screen). |
| POST | /api/v1/tenants | Create tenant. |
| GET | /api/v1/tenants/{id} | Tenant detail. |
| PUT | /api/v1/tenants/{id} | Update tenant (updatedAt or null). |
| PATCH | /api/v1/tenants/{id}/status | Activate/deactivate tenant. |
| GET | /api/v1/users | User list. |
| POST | /api/v1/users | Create user. |
| GET | /api/v1/users/{id} | User detail. |
| PUT | /api/v1/users/{id} | Update user (updatedAt, groupIds; email immutable). |
| PATCH | /api/v1/users/{id}/status | Activate/deactivate user. |
| GET | /api/v1/user-groups | User group list. |
| POST | /api/v1/user-groups | Create user group. |
| GET | /api/v1/user-groups/{id} | User group detail. |
| PUT | /api/v1/user-groups/{id} | Update user group. |
| PATCH | /api/v1/user-groups/{id}/status | Activate/deactivate user group. |
| GET | /api/v1/roles | Role list. |
| POST | /api/v1/roles | Create role. |
| GET | /api/v1/roles/{id} | Role detail. |
| PUT | /api/v1/roles/{id} | Update role (updatedAt, permissionIds). |
| PATCH | /api/v1/roles/{id}/status | Activate/deactivate role. |
| GET | /api/v1/permissions | Permission matrix (System Admin only). |
| GET | /api/v1/audit-logs | Audit log list (filters, pagination). |

**Contract details**: See `specs/007-user-management-api/contracts/` and `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md` for request/response shapes and updatedAt rules.
