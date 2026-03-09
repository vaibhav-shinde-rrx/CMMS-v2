# Quickstart: User Management REST API (007)

**Feature**: 007-user-management-api  
**Prerequisites**: Backend and PostgreSQL running; Phase 3 auth (006) in place — login, JWT, get_current_user, require_permission. Seed has run (system user and System tenant exist).

---

## 1. Get an access token

Log in as System Admin (or a user with the required permissions):

**PowerShell:**

```powershell
$login = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/login" -Method POST -ContentType "application/json" -Body '{"email":"vaibhavshinderrx@gmail.com","password":"SystemPass1!"}'
$TOKEN = $login.access_token
```

**Bash / curl:**

```bash
LOGIN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login -H "Content-Type: application/json" -d '{"email":"vaibhavshinderrx@gmail.com","password":"SystemPass1!"}')
TOKEN=$(echo $LOGIN | jq -r '.access_token')
```

Use `$TOKEN` (or `$env:TOKEN`) in the examples below. Replace with your backend base URL if different (e.g. `http://localhost:8000`).

---

## 2. Tenants

**List (default: active only)**

```bash
curl -s "http://localhost:8000/api/v1/tenants?pageNumber=1&pageSize=20" -H "Authorization: Bearer $TOKEN"
```

Optional: `&search=System` or `&isActive=false` to include inactive.

**Create**

```bash
curl -s -X POST http://localhost:8000/api/v1/tenants -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
  "tenantName": "Acme Corp",
  "description": "Acme tenant",
  "primaryContactName": "Jane Doe",
  "primaryContactEmail": "jane@acme.com",
  "primaryContactPhone": "+1-555-000-0000"
}'
```

Response includes **tenantCode** (system-generated). Use returned `tenantId` for users/groups/roles.

**Get by id**

```bash
curl -s "http://localhost:8000/api/v1/tenants/{tenantId}" -H "Authorization: Bearer $TOKEN"
```

**Update** (include current `updatedAt` from get/list)

```bash
curl -s -X PUT "http://localhost:8000/api/v1/tenants/{tenantId}" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
  "tenantName": "Acme Corp Updated",
  "updatedAt": "2026-03-08T12:00:00Z"
}'
```

**Status change**

```bash
curl -s -X PATCH "http://localhost:8000/api/v1/tenants/{tenantId}/status" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"isActive": false, "updatedAt": "2026-03-08T12:00:00Z"}'
```

Deactivation returns 400 if the tenant has active users, groups, or roles.

---

## 3. Users

**List** (tenant-scoped from JWT)

```bash
curl -s "http://localhost:8000/api/v1/users?pageNumber=1&pageSize=20" -H "Authorization: Bearer $TOKEN"
```

Optional: `&search=john`, `&isActive=false`, `&groupId={userGroupId}`.

**Create** (tenantId + at least one groupId; password required)

```bash
curl -s -X POST http://localhost:8000/api/v1/users -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
  "firstName": "John",
  "lastName": "Doe",
  "email": "john.doe@acme.com",
  "password": "SecurePass1!",
  "tenantId": "{tenantId}",
  "groupIds": ["{userGroupId}"]
}'
```

**Get details** (includes groups and derived roles)

```bash
curl -s "http://localhost:8000/api/v1/users/{userId}" -H "Authorization: Bearer $TOKEN"
```

**Update** (email immutable; include updatedAt)

```bash
curl -s -X PUT "http://localhost:8000/api/v1/users/{userId}" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
  "firstName": "John",
  "lastName": "Doe Updated",
  "groupIds": ["{userGroupId}"],
  "updatedAt": "2026-03-08T12:00:00Z"
}'
```

**Status**

```bash
curl -s -X PATCH "http://localhost:8000/api/v1/users/{userId}/status" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"isActive": false, "updatedAt": "2026-03-08T12:00:00Z"}'
```

---

## 4. User groups

**List**

```bash
curl -s "http://localhost:8000/api/v1/user-groups?pageNumber=1&pageSize=20" -H "Authorization: Bearer $TOKEN"
```

**Create**

```bash
curl -s -X POST http://localhost:8000/api/v1/user-groups -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
  "groupName": "Maintenance Team",
  "description": "Maintenance staff",
  "roleIds": ["{roleId}"]
}'
```

**Get details** (roles + user count)

```bash
curl -s "http://localhost:8000/api/v1/user-groups/{groupId}" -H "Authorization: Bearer $TOKEN"
```

**Update** (include updatedAt)

```bash
curl -s -X PUT "http://localhost:8000/api/v1/user-groups/{groupId}" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
  "groupName": "Maintenance Team",
  "description": "Updated",
  "roleIds": ["{roleId}"],
  "updatedAt": "2026-03-08T12:00:00Z"
}'
```

**Status** — deactivation fails with 400 if any active users are in the group.

```bash
curl -s -X PATCH "http://localhost:8000/api/v1/user-groups/{groupId}/status" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"isActive": false, "updatedAt": "2026-03-08T12:00:00Z"}'
```

---

## 5. Roles

**List**

```bash
curl -s "http://localhost:8000/api/v1/roles?pageNumber=1&pageSize=20" -H "Authorization: Bearer $TOKEN"
```

**Create** (at least one permissionId; use IDs from GET /permissions)

```bash
curl -s -X POST http://localhost:8000/api/v1/roles -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
  "roleName": "Maintenance Supervisor",
  "description": "Full maintenance access",
  "permissionIds": ["{modulePermissionId1}", "{modulePermissionId2}"]
}'
```

**Get details** (permissions + group count)

```bash
curl -s "http://localhost:8000/api/v1/roles/{roleId}" -H "Authorization: Bearer $TOKEN"
```

**Update** (at least one permission; include updatedAt)

```bash
curl -s -X PUT "http://localhost:8000/api/v1/roles/{roleId}" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
  "roleName": "Maintenance Supervisor",
  "permissionIds": ["{modulePermissionId}"],
  "updatedAt": "2026-03-08T12:00:00Z"
}'
```

**Status** — deactivation fails with 400 if any active group_roles exist.

```bash
curl -s -X PATCH "http://localhost:8000/api/v1/roles/{roleId}/status" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"isActive": false, "updatedAt": "2026-03-08T12:00:00Z"}'
```

---

## 6. Permissions (System Admin only)

**List** (403 if caller is not System Admin)

```bash
curl -s "http://localhost:8000/api/v1/permissions?pageNumber=1&pageSize=100" -H "Authorization: Bearer $TOKEN"
```

Optional: `&search=USER`, `&isActive=true`. Use returned `modulePermissionId` values when creating/updating roles.

---

## 7. Audit logs (in scope)

GET /api/v1/audit-logs is implemented in this phase:

```bash
curl -s "http://localhost:8000/api/v1/audit-logs?pageNumber=1&pageSize=20" -H "Authorization: Bearer $TOKEN"
```

Optional: `entityName=TENANT`, `actionType=TENANT_CREATE`, `startDate=...`, `endDate=...`, `tenantId=...`. Tenant Admin sees only their tenant; System Admin sees all.

---

## 8. Error responses

All errors use a structured body:

```json
{
  "errorCode": "TENANT_DUPLICATE_NAME",
  "message": "Tenant name already exists.",
  "details": {}
}
```

Typical status codes: 401 (auth), 403 (permission), 404 (not found), 400 (validation/dependencies), 409 (duplicate/concurrency).

---

## 9. OpenAPI & smoke test

- **Swagger UI**: http://localhost:8000/docs  
- **OpenAPI JSON**: http://localhost:8000/openapi.json (FastAPI default)

Start the backend (e.g. `uv run uvicorn app.main:app --reload` from `backend/`), then open `/docs` to confirm the API and all 007 endpoints are present.

Regenerate the frontend client after backend API changes (`scripts/generate-client.sh` or `.ps1`).

---

## 10. Validation checklist (Phase 9)

Run in order with a valid `$TOKEN` (System Admin). Confirm each returns 200/201 and expected shape.

| Step | Action | Expected |
|------|--------|----------|
| 1 | GET /api/v1/tenants?pageNumber=1&pageSize=10 | 200; totalCount, items, totalPages |
| 2 | POST /api/v1/tenants (body as in §2) | 201; tenantCode in response |
| 3 | GET /api/v1/users?pageNumber=1&pageSize=10 | 200; totalCount, items |
| 4 | POST /api/v1/users (tenantId + groupIds from list) | 201; groups, derivedRoles |
| 5 | GET /api/v1/user-groups?pageNumber=1&pageSize=10 | 200; totalCount, items |
| 6 | POST /api/v1/user-groups (groupName, optional roleIds) | 201; roles, userCount |
| 7 | GET /api/v1/roles?pageNumber=1&pageSize=10 | 200; totalCount, items |
| 8 | POST /api/v1/roles (roleName, permissionIds from GET /permissions) | 201; permissions, groupCount |
| 9 | GET /api/v1/permissions?pageNumber=1&pageSize=100 | 200 (System Admin only); totalCount, items |
| 10 | GET /api/v1/audit-logs?pageNumber=1&pageSize=20 | 200; totalCount, items |

All list responses include **totalCount**, **pageNumber**, **pageSize**, **totalPages** (FR-020). GET-by-id returns **404** when entity is out of scope (never 403). Deactivation returns **400** with structured **details** (e.g. activeUserCount, activeGroupCount, activeRoleCount) when blocked by dependencies (FR-021).
