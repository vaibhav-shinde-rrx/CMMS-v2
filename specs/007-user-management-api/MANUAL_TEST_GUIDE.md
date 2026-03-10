# Manual Test Guide: User Management API (007)

**Feature**: 007-user-management-api (and 006-own-auth-authorization)  
**Purpose**: End-to-end manual testing in **dependency order** with Requestly, Postman, or similar. Every API in 007 is covered with examples.

**Prerequisites**: Backend running; PostgreSQL up; migrations applied; seed run. **Seed System Admin** (from `backend/app/db/init_db.py`): email `vaibhavshinderrx@gmail.com`, password `SystemPass1!`.

---

## ⚠️ Understanding 409 Concurrency Errors (TENANT_CONCURRENCY, ROLE_CONCURRENCY, etc.)

**What you see:** PUT (update) or PATCH (status) returns `409` with `errorCode` like `TENANT_CONCURRENCY`, `ROLE_CONCURRENCY`, `GROUP_CONCURRENCY`, or `USER_CONCURRENCY` and message "… was updated by another user."

**Root cause:** The API uses **optimistic locking**: the request body must include `updatedAt` set to the **exact** value the server last returned for that resource. If you send a different value (or a timestamp you typed manually), the server treats it as a concurrent change and returns 409.

**Rule:**

1. **Before every PUT or PATCH (update/status):** either **GET the resource** and copy the `updatedAt` from the response, or use the `updatedAt` from the **previous** PUT/PATCH response for that same resource.
2. If the GET (or create) response has **`updatedAt`: `null`** (entity was never updated), send **`"updatedAt": null`** in the body — not a datetime string.
3. If the response has **`updatedAt`: `"2026-03-09T17:06:37.671044"`** (or with `Z`/`+00:00`), send that **exact** string in the body. Do **not** type another timestamp (e.g. `"2026-03-09T08:34:50.000000"`) or you will get 409.

**Summary:** Use the **exact** `updatedAt` from the last GET or PUT/PATCH for that entity. Never guess or reuse a value from another entity.

---

## Environment Setup

Create an environment with:

| Variable    | Value                         |
|------------|---------------------------------|
| BASE_URL   | http://localhost:8000           |
| TOKEN      | \<paste access_token after login\> |

Use in requests: URL `{{BASE_URL}}/api/v1/...`, Header **Authorization**: `Bearer {{TOKEN}}`.

**Token expired?** If you see 401 or `AUTH_TOKEN_INVALID`, run **Login** again and update `{{TOKEN}}`, then retry.

---

## Test Sequence (Dependency Order)

Entities depend on each other: **Permissions** (read-only) → **Tenants** → **Roles** (need tenant + permission IDs) → **User Groups** (need tenant + role IDs) → **Users** (need tenant + group IDs). Follow the order below so IDs are available.

---

## 1. Auth

### 1.1 Login

- **Method:** `POST`
- **URL:** `{{BASE_URL}}/api/v1/auth/login`
- **Headers:** `Content-Type: application/json`
- **Body:**

```json
{
  "email": "vaibhavshinderrx@gmail.com",
  "password": "SystemPass1!"
}
```

**Expected:** `200 OK` with `access_token`, `refresh_token`, `token_type`, `expires_in`. Save `access_token` as `{{TOKEN}}`.

---

### 1.2 GET /users/me

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/users/me`
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` with `user_id`, `email`, `tenant_id`, `permissions` (e.g. `TENANT_VIEW`, `USER_VIEW`). Confirms System Admin and permissions.

---

## 2. Permissions (System Admin only)

**Purpose:** Get `modulePermissionId` values needed to create Roles. Only System Admin can call this.

### 2.1 List permissions

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/permissions?pageNumber=1&pageSize=100`
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — `items` (each with `modulePermissionId`, `moduleName`, `permissionName`, `permissionKey`, `isActive`, …), `totalCount`, `pageNumber`, `pageSize`, `totalPages`.

**Example use:** Copy a few `modulePermissionId` values (e.g. for TENANT_VIEW, USER_VIEW) into a variable or note for creating roles. You need at least one valid permission per role.

**Expected (non–System Admin):** `403` with `detail.errorCode`: `PERMISSION_DENIED`, `detail.message`: "Only System Administrators can access the permission catalog."

---

## 3. Tenants

### 3.1 List tenants

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/tenants?pageNumber=1&pageSize=10`
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — `items`, `totalCount`, `pageNumber`, `pageSize`, `totalPages`. Default is active-only; add `isActive=false` to include inactive.

---

### 3.2 Create Tenant A (e.g. "Acme Corp")

- **Method:** `POST`
- **URL:** `{{BASE_URL}}/api/v1/tenants`
- **Headers:** `Content-Type: application/json`, Authorization: Bearer `{{TOKEN}}`
- **Body:**

```json
{
  "tenantName": "Acme Corp",
  "description": "Manual test tenant A",
  "primaryContactName": "Primary A",
  "primaryContactEmail": "primary.a@acme.example.com",
  "primaryContactPhone": "+1111111111"
}
```

**Expected:** `201 Created` — `tenantId`, `tenantCode`, `tenantName`, `updatedAt`: `null`. **Save `tenantId`** as `TENANT_A_ID` (or env var).

---

### 3.3 Create Tenant B (e.g. "Beta Industries")

- **Method:** `POST`
- **URL:** `{{BASE_URL}}/api/v1/tenants`
- **Body:** Same shape, e.g. `tenantName`: "Beta Industries", different contact details.

**Expected:** `201 Created`. **Save `tenantId`** as `TENANT_B_ID`.

---

### 3.4 Get Tenant by ID (required before Update/Status)

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/tenants/{{TENANT_A_ID}}`
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — full tenant. **Copy `updatedAt`** from the response (will be `null` if never updated). You must use this exact value in the next PUT or PATCH.

---

### 3.5 Update Tenant

- **Method:** `PUT`
- **URL:** `{{BASE_URL}}/api/v1/tenants/{{TENANT_A_ID}}`
- **Headers:** `Content-Type: application/json`, Authorization: Bearer `{{TOKEN}}`
- **Body:** Use the **exact** `updatedAt` from 3.4. If it was `null`:

```json
{
  "tenantName": "Acme Corp Updated",
  "updatedAt": null
}
```

If it was a datetime, use that exact string, e.g.:

```json
{
  "tenantName": "Acme Corp Updated",
  "updatedAt": "2026-03-09T17:06:37.671044"
}
```

**Expected:** `200 OK` — response includes a new `updatedAt`. Use that new value for the next update or status call. **Wrong or stale `updatedAt` → 409** `TENANT_CONCURRENCY`.

---

### 3.6 Tenant Status (Activate/Deactivate)

- **Method:** `PATCH`
- **URL:** `{{BASE_URL}}/api/v1/tenants/{{TENANT_A_ID}}/status`
- **Body:** Use **current** `updatedAt` from last GET or PUT. If current value is `null`:

```json
{
  "isActive": false,
  "updatedAt": null
}
```

Otherwise use the exact datetime from the response.

**Expected (no active users/groups/roles):** `200 OK` — tenant with `isActive`: false.  
**Expected (has active users/groups/roles):** `400` — `errorCode`: `TENANT_DEACTIVATE_DEPENDENCIES`, `details`: `activeUserCount`, `activeGroupCount`, `activeRoleCount`.  
**Wrong `updatedAt`:** `409` `TENANT_CONCURRENCY`.

---

## 4. Roles (per tenant)

Roles require a tenant (JWT tenant for Tenant Admin; optional `tenantId` for System Admin) and valid `permissionIds` from GET /permissions.

### 4.1 List roles

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/roles?pageNumber=1&pageSize=10`
- **Optional:** `tenantId={{TENANT_A_ID}}` (System Admin)
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — paginated list.

---

### 4.2 Create Role for Tenant A

- **Method:** `POST`
- **URL:** `{{BASE_URL}}/api/v1/roles`
- **Headers:** `Content-Type: application/json`, Authorization: Bearer `{{TOKEN}}`
- **Body:** Use `permissionIds` from 2.1 (at least one). Role is created in the **current user’s tenant** for Tenant Admin; for System Admin the scope is resolved (often JWT tenant). Example:

```json
{
  "roleName": "Tenant Admin Role A",
  "description": "Admin role for Acme",
  "permissionIds": ["c012cb96-d40f-459a-822a-a9f3f173aff5", "bf880216-f734-4053-9500-15874d0c5c65"]
}
```

*(Replace UUIDs with real `modulePermissionId` values from GET /permissions.)*

**Expected:** `201 Created` — `roleId`, `tenantId`, `updatedAt`: `null`. **Save `roleId`** as `ROLE_A_ID`.

---

### 4.3 Get Role (before Update/Status)

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/roles/{{ROLE_A_ID}}`

**Expected:** `200 OK` — `permissions`, `groupCount`. **Copy `updatedAt`** for next PUT/PATCH.

---

### 4.4 Update Role

- **Method:** `PUT`
- **URL:** `{{BASE_URL}}/api/v1/roles/{{ROLE_A_ID}}`
- **Body:** At least one `permissionId`; `updatedAt` must be **exact** value from 4.3 (or previous PUT). If `updatedAt` was `null`:

```json
{
  "roleName": "Tenant Admin Role A Updated",
  "description": "Updated",
  "permissionIds": ["c012cb96-d40f-459a-822a-a9f3f173aff5", "bf880216-f734-4053-9500-15874d0c5c65"],
  "updatedAt": null
}
```

**Expected:** `200 OK`. Wrong `updatedAt` → 409 `ROLE_CONCURRENCY`.

---

### 4.5 Role Status

- **Method:** `PATCH`
- **URL:** `{{BASE_URL}}/api/v1/roles/{{ROLE_A_ID}}/status`
- **Body:** Use current `updatedAt` from GET or last PUT (e.g. `null` if never updated):

```json
{
  "isActive": false,
  "updatedAt": null
}
```

**Expected:** `200 OK` or `400` with `ROLE_DEACTIVATE_DEPENDENCIES` and `details.activeGroupCount` if the role is assigned to **active** groups. Wrong `updatedAt` → 409.

---

## 5. User Groups (per tenant)

User groups need a tenant and optional `roleIds` (from roles in that tenant).

### 5.1 List user groups

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/user-groups?pageNumber=1&pageSize=10`
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — paginated list.

---

### 5.2 Create User Group for Tenant A

- **Method:** `POST`
- **URL:** `{{BASE_URL}}/api/v1/user-groups`
- **Body:**

```json
{
  "groupName": "Acme Admins",
  "description": "Admins for Acme Corp",
  "roleIds": ["{{ROLE_A_ID}}"]
}
```

**Expected:** `201 Created` — `userGroupId`, `updatedAt`: `null`. **Save `userGroupId`** as `GROUP_A_ID`.

---

### 5.3 Get User Group (before Update/Status)

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/user-groups/{{GROUP_A_ID}}`

**Expected:** `200 OK` — `roles`, `userCount`. **Copy `updatedAt`** for next PUT/PATCH.

---

### 5.4 Update User Group

- **Method:** `PUT`
- **URL:** `{{BASE_URL}}/api/v1/user-groups/{{GROUP_A_ID}}`
- **Body:** Use **exact** `updatedAt` from 5.3 (or previous PUT). If `null`:

```json
{
  "groupName": "Acme Admins Updated",
  "description": "Updated",
  "roleIds": ["{{ROLE_A_ID}}"],
  "updatedAt": null
}
```

**Expected:** `200 OK`. Wrong `updatedAt` → 409 `GROUP_CONCURRENCY`.

---

### 5.5 User Group Status

- **Method:** `PATCH`
- **URL:** `{{BASE_URL}}/api/v1/user-groups/{{GROUP_A_ID}}/status`
- **Body:** Current `updatedAt` (e.g. `null`):

```json
{
  "isActive": false,
  "updatedAt": null
}
```

**Expected:** `200 OK` or `400` with `details.activeUserCount` if group has active members. Wrong `updatedAt` → 409.

---

## 6. Users (per tenant + groups)

Users require a tenant and at least one `groupId` (from that tenant).

### 6.1 List users

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/users?pageNumber=1&pageSize=10`
- **Optional:** `tenantId={{TENANT_A_ID}}` (System Admin)
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — paginated list.

---

### 6.2 Create User 1 (e.g. Tenant Admin for Acme)

- **Method:** `POST`
- **URL:** `{{BASE_URL}}/api/v1/users`
- **Body:**

```json
{
  "firstName": "Alice",
  "lastName": "Admin",
  "email": "alice.admin@acme.example.com",
  "password": "SecurePass1!",
  "tenantId": "{{TENANT_A_ID}}",
  "groupIds": ["{{GROUP_A_ID}}"]
}
```

**Expected:** `201 Created` — `userId`, `groups`, `derivedRoles`; no `password`. **Save `userId`** as `USER_1_ID`.

---

### 6.3 Create User 2 (e.g. second user in same tenant)

- **Method:** `POST`
- **URL:** `{{BASE_URL}}/api/v1/users`
- **Body:** Same shape, different `firstName`, `lastName`, `email` (e.g. `bob.user@acme.example.com`), same `tenantId` and `groupIds` (or another group in same tenant).

**Expected:** `201 Created`. **Save `userId`** as `USER_2_ID`.

---

### 6.4 Get User (before Update/Status)

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/users/{{USER_1_ID}}`

**Expected:** `200 OK`. **Copy `updatedAt`** for next PUT/PATCH.

---

### 6.5 Update User

- **Method:** `PUT`
- **URL:** `{{BASE_URL}}/api/v1/users/{{USER_1_ID}}`
- **Body:** `updatedAt` must be **exact** value from 6.4. Email is immutable. Example (if `updatedAt` was `null`):

```json
{
  "firstName": "Alice",
  "lastName": "Admin Updated",
  "groupIds": ["{{GROUP_A_ID}}"],
  "updatedAt": null
}
```

**Expected:** `200 OK`. Wrong `updatedAt` → 409 `USER_CONCURRENCY`.

---

### 6.6 User Status

- **Method:** `PATCH`
- **URL:** `{{BASE_URL}}/api/v1/users/{{USER_1_ID}}/status`
- **Body:** Current `updatedAt` from GET or last PUT:

```json
{
  "isActive": false,
  "updatedAt": null
}
```

**Expected:** `200 OK`. Wrong `updatedAt` → 409.

---

## 7. Audit Logs

**Permission:** GET audit-logs requires **TENANT_VIEW** (same as tenant list). Tenant Admin sees only their tenant; System Admin sees all or can filter by `tenantId`.

### 7.1 List audit logs (no filter)

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/audit-logs?pageNumber=1&pageSize=20`
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — `items` (each with `auditId`, `entityName`, `entityId`, `actionType`, `oldValue`, `newValue`, `changedAt`, `changedBy`, `tenantId`), `totalCount`, `pageNumber`, `pageSize`, `totalPages`.

**As Tenant Admin:** All items have `tenantId` equal to your JWT tenant.  
**As System Admin:** Items from all tenants.

---

### 7.2 List audit logs with filters (System Admin)

- **Method:** `GET`
- **URL:** `{{BASE_URL}}/api/v1/audit-logs?pageNumber=1&pageSize=20&entityName=TENANT&tenantId={{TENANT_A_ID}}`
- **Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — only entries for entity `TENANT` and the given `tenantId`. Optional: `entityId`, `actionType`, `changedBy`, `startDate`, `endDate` (ISO 8601).

---

## 8. Quick Checklist (all 007 APIs)

| #  | Action | Expected |
|----|--------|----------|
| 1  | POST /auth/login (vaibhavshinderrx@gmail.com, SystemPass1!) | 200; save token |
| 2  | GET /users/me | 200; permissions present |
| 3  | GET /permissions | 200 (System Admin); 403 otherwise |
| 4  | GET /tenants | 200; totalCount, items |
| 5  | POST /tenants (Tenant A, Tenant B) | 201; save tenantIds |
| 6  | GET /tenants/{{id}} → copy updatedAt | 200 |
| 7  | PUT /tenants/{{id}} (updatedAt from GET) | 200 |
| 8  | PATCH /tenants/{{id}}/status (updatedAt from GET/PUT) | 200 or 400 with details |
| 9  | GET /roles, POST /roles (permissionIds from 3) | 200, 201; save roleId |
| 10 | GET /roles/{{id}} → copy updatedAt; PUT/PATCH status | 200 |
| 11 | GET /user-groups, POST /user-groups (roleIds) | 200, 201; save groupId |
| 12 | GET /user-groups/{{id}} → copy updatedAt; PUT/PATCH status | 200 |
| 13 | GET /users, POST /users (tenantId, groupIds) | 200, 201; save userId |
| 14 | GET /users/{{id}} → copy updatedAt; PUT/PATCH status | 200 |
| 15 | GET /audit-logs (and with filters) | 200 |

---

## References

- **FRD**: `ref_docs/CMMS – User Management Module – FRD 1.pdf`
- **Data model**: `specs/007-user-management-api/data-model.md`
- **Contracts**: `specs/007-user-management-api/contracts/`
- **Seed**: `backend/app/db/init_db.py` — `SYSTEM_EMAIL` = `vaibhavshinderrx@gmail.com`, password `SystemPass1!`
