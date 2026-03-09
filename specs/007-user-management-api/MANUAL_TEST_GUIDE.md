# Manual Test Guide: User Management API (Requestly / Postman)

**Feature**: 007-user-management-api (and 006-own-auth-authorization)  
**Purpose**: End-to-end manual testing with Requestly, Postman, or similar. Use environment variables for base URL and token.

**Prerequisites**: Backend running; PostgreSQL up; migrations applied; seed run (System Admin user exists). Seed email/password are in `backend/app/db/init_db.py` (e.g. `SYSTEM_EMAIL`, password `SystemPass1!`). If your seed uses different credentials, substitute them below.

---

## 1️⃣ Auth Testing

### Request 1 — Login

**Create request:**

- **Method**: `POST`
- **URL**: `http://localhost:8000/api/v1/auth/login`

**Headers**

| Key             | Value           |
|-----------------|-----------------|
| Content-Type    | application/json |

**Body (JSON)**

```json
{
  "email": "system@system.local",
  "password": "SystemPass1!"
}
```

*(Replace with your seed System Admin email/password if different.)*

**Click Send.**

**Expected response:** `200 OK`

```json
{
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

Copy the `access_token` for the next step.

---

## 2️⃣ Save Token as Environment Variable (Best Practice)

In Requestly/Postman create an environment with:

| Variable   | Value                     |
|-----------|----------------------------|
| BASE_URL  | http://localhost:8000     |
| TOKEN     | \<paste access_token here\> |

Then use in requests:

- URL: `{{BASE_URL}}/api/v1/...`
- Authorization: Bearer `{{TOKEN}}`

---

## 3️⃣ Test GET /users/me

**Request:**

- **Method**: `GET`
- **URL**: `{{BASE_URL}}/api/v1/users/me`

**Authorization**

- Type: **Bearer Token**
- Token: `{{TOKEN}}`

**Expected response:** `200 OK`

Response should contain: `user_id`, `email`, `tenant_id`, `permissions` (array of keys e.g. `TENANT_VIEW`, `USER_VIEW`).

---

## 4️⃣ Test Tenants APIs

### List Tenants

**Request:**

- **Method**: `GET`
- **URL**: `{{BASE_URL}}/api/v1/tenants?pageNumber=1&pageSize=10`
- **Authorization**: Bearer `{{TOKEN}}`

**Expected:** `200 OK`

Response contains: `items`, `totalCount`, `pageNumber`, `pageSize`, `totalPages`.

---

### Create Tenant

**Request:**

- **Method**: `POST`
- **URL**: `{{BASE_URL}}/api/v1/tenants`

**Headers**

| Key             | Value             |
|-----------------|-------------------|
| Content-Type    | application/json  |
| Authorization   | Bearer {{TOKEN}}  |

**Body (JSON)**

```json
{
  "tenantName": "Manual Test Tenant",
  "description": "Created by manual test",
  "primaryContactName": "Primary Contact",
  "primaryContactEmail": "primary@example.com",
  "primaryContactPhone": "+1234567890"
}
```

**Expected:** `201 Created`

Response includes: `tenantId`, `tenantCode`, `tenantName`. **Save `tenantId`** for later requests (e.g. as env var `TENANT_ID`).

---

### Get Tenant by ID

**Request:**

- **Method**: `GET`
- **URL**: `{{BASE_URL}}/api/v1/tenants/{{TENANT_ID}}`
- **Authorization**: Bearer `{{TOKEN}}`

**Expected:** `200 OK`

Response includes full tenant; note `updatedAt` (may be `null` if never updated). You will need this for Update and Status.

---

### Update Tenant

**Request:**

- **Method**: `PUT`
- **URL**: `{{BASE_URL}}/api/v1/tenants/{{TENANT_ID}}`

**Headers**

| Key             | Value             |
|-----------------|-------------------|
| Content-Type    | application/json  |
| Authorization   | Bearer {{TOKEN}}  |

**Body (JSON)**

- If GET tenant returned **`updatedAt`: `null`** (never updated), send `null` or omit `updatedAt`:

```json
{
  "tenantName": "Manual Test Tenant Updated",
  "updatedAt": null
}
```

- If GET tenant returned **`updatedAt`: `"2026-03-09T08:34:50.000000"`**, send that exact value:

```json
{
  "tenantName": "Manual Test Tenant Updated",
  "updatedAt": "2026-03-09T08:34:50.000000"
}
```

**Expected:** `200 OK`

**Other outcomes:** `409` with `errorCode`: `TENANT_CONCURRENCY` if `updatedAt` does not match current value; `TENANT_DUPLICATE_NAME` if name exists for another tenant.

---

### Tenant Status (Activate / Deactivate)

**Request:**

- **Method**: `PATCH`
- **URL**: `{{BASE_URL}}/api/v1/tenants/{{TENANT_ID}}/status`

**Headers**

| Key             | Value             |
|-----------------|-------------------|
| Content-Type    | application/json  |
| Authorization   | Bearer {{TOKEN}}  |

**Body (JSON)**

- If GET tenant had **`updatedAt`: `null`**, use:

```json
{
  "isActive": false,
  "updatedAt": null
}
```

- If GET tenant had a datetime, use that value:

```json
{
  "isActive": false,
  "updatedAt": "2026-03-09T08:34:50.000000"
}
```

**Expected (no dependencies):** `200 OK` — tenant with `isActive`: `false`.

**Expected (has active users/groups/roles):** `400 Bad Request` — body has `errorCode`: `TENANT_DEACTIVATE_DEPENDENCIES` and `details` with `activeUserCount`, `activeGroupCount`, `activeRoleCount`.

**Other:** `409` with `TENANT_CONCURRENCY` if `updatedAt` does not match.

---

## 5️⃣ Test Users APIs

### List Users

**Request:** `GET {{BASE_URL}}/api/v1/users?pageNumber=1&pageSize=10`  
**Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK` — `items`, `totalCount`, `pageNumber`, `pageSize`, `totalPages`. Optional query: `tenantId` (System Admin only), `search`, `isActive`, `groupId`.

---

### Create User

**Request:** `POST {{BASE_URL}}/api/v1/users`

**Headers:** Content-Type: `application/json`, Authorization: Bearer `{{TOKEN}}`

**Body (JSON)**

```json
{
  "firstName": "Jane",
  "lastName": "Doe",
  "email": "jane.doe@example.com",
  "password": "SecurePass1!",
  "tenantId": "{{TENANT_ID}}",
  "groupIds": ["{{GROUP_ID}}"]
}
```

*(Use a real `groupId` from GET /user-groups for that tenant.)*

**Expected:** `201 Created` — user with `groups`, `derivedRoles`; no `password` in response.

**Other:** `409` `USER_DUPLICATE_EMAIL`; `400` for invalid/missing tenant or groupIds.

---

### Get User

**Request:** `GET {{BASE_URL}}/api/v1/users/{{USER_ID}}`  
**Authorization:** Bearer `{{TOKEN}}`

**Expected:** `200 OK`. Out-of-scope or invalid ID: `404`.

---

### Update User

**Request:** `PUT {{BASE_URL}}/api/v1/users/{{USER_ID}}`

**Body (JSON)** — include `updatedAt` from GET (or `null` if GET returned `null`):

```json
{
  "firstName": "Jane",
  "lastName": "Doe Updated",
  "groupIds": ["{{GROUP_ID}}"],
  "updatedAt": null
}
```

**Expected:** `200 OK`. Wrong `updatedAt`: `409` `USER_CONCURRENCY`.

---

### User Status

**Request:** `PATCH {{BASE_URL}}/api/v1/users/{{USER_ID}}/status`

**Body (JSON)**

```json
{
  "isActive": false,
  "updatedAt": null
}
```

*(Use `updatedAt` from GET user, or `null` if never updated.)*

**Expected:** `200 OK`. Wrong `updatedAt`: `409`.

---

## 6️⃣ Test User Groups APIs

### List User Groups

**Request:** `GET {{BASE_URL}}/api/v1/user-groups?pageNumber=1&pageSize=10`  
**Authorization:** Bearer `{{TOKEN}}`

Optional query: `tenantId`, `search`, `isActive`. **Expected:** `200 OK` — paginated list.

---

### Create User Group

**Request:** `POST {{BASE_URL}}/api/v1/user-groups`

**Body (JSON)**

```json
{
  "groupName": "Manual Test Group",
  "description": "Created by manual test",
  "roleIds": ["{{ROLE_ID}}"]
}
```

**Expected:** `201 Created`. Duplicate name (same tenant): `409` `GROUP_DUPLICATE_NAME`. Invalid `roleIds`: `400`.

---

### Get User Group

**Request:** `GET {{BASE_URL}}/api/v1/user-groups/{{GROUP_ID}}`  
**Expected:** `200 OK` — `roles`, `userCount`. Out-of-scope: `404`.

---

### Update User Group

**Request:** `PUT {{BASE_URL}}/api/v1/user-groups/{{GROUP_ID}}`

**Body (JSON)** — `updatedAt` from GET or `null` if never updated:

```json
{
  "groupName": "Manual Test Group Updated",
  "description": "Updated",
  "roleIds": ["{{ROLE_ID}}"],
  "updatedAt": null
}
```

**Expected:** `200 OK`. Wrong `updatedAt`: `409`. Duplicate name: `409`.

---

### User Group Status

**Request:** `PATCH {{BASE_URL}}/api/v1/user-groups/{{GROUP_ID}}/status`

**Body (JSON)**

```json
{
  "isActive": false,
  "updatedAt": null
}
```

**Expected:** `200 OK` or `400` with `details.activeUserCount` if group has active members. Wrong `updatedAt`: `409`.

---

## 7️⃣ Test Roles APIs

### List Roles

**Request:** `GET {{BASE_URL}}/api/v1/roles?pageNumber=1&pageSize=10`  
**Authorization:** Bearer `{{TOKEN}}`

Optional: `tenantId`, `search`, `isActive`. **Expected:** `200 OK` — paginated list.

---

### Create Role

**Request:** `POST {{BASE_URL}}/api/v1/roles`

**Body (JSON)** — get valid `permissionIds` from GET /permissions (System Admin only):

```json
{
  "roleName": "Manual Test Role",
  "description": "Created by manual test",
  "permissionIds": ["{{MODULE_PERMISSION_ID}}"]
}
```

**Expected:** `201 Created`. Duplicate name: `409` `ROLE_DUPLICATE_NAME`. Invalid/inactive permission: `400` `ROLE_INVALID_PERMISSION`.

---

### Get Role

**Request:** `GET {{BASE_URL}}/api/v1/roles/{{ROLE_ID}}`  
**Expected:** `200 OK` — `permissions`, `groupCount`. Out-of-scope: `404`.

---

### Update Role

**Request:** `PUT {{BASE_URL}}/api/v1/roles/{{ROLE_ID}}`

**Body (JSON)** — at least one `permissionId`; `updatedAt` from GET or `null`:

```json
{
  "roleName": "Manual Test Role Updated",
  "description": "Updated",
  "permissionIds": ["{{MODULE_PERMISSION_ID}}"],
  "updatedAt": null
}
```

**Expected:** `200 OK`. Wrong `updatedAt`: `409`. Invalid permission: `400`.

---

### Role Status

**Request:** `PATCH {{BASE_URL}}/api/v1/roles/{{ROLE_ID}}/status`

**Body (JSON)**

```json
{
  "isActive": false,
  "updatedAt": null
}
```

**Expected:** `200 OK` or `400` with `details.activeGroupCount` if role is assigned to active groups. Wrong `updatedAt`: `409`.

---

## 8️⃣ Test Permissions API (System Admin only)

**Request:** `GET {{BASE_URL}}/api/v1/permissions?pageNumber=1&pageSize=10`  
**Authorization:** Bearer `{{TOKEN}}` (must be System Admin)

**Expected (System Admin):** `200 OK` — `items`, `totalCount`, `pageNumber`, `pageSize`, `totalPages`.

**Expected (non–System Admin):** `403` — `errorCode`: `PERMISSION_DENIED`, message "Only System Administrators can access the permission catalog."

---

## 9️⃣ Test Audit Logs API

**Request:** `GET {{BASE_URL}}/api/v1/audit-logs?pageNumber=1&pageSize=10`  
**Authorization:** Bearer `{{TOKEN}}`

Optional query: `entityName`, `entityId`, `actionType`, `changedBy`, `startDate`, `endDate`, `tenantId` (System Admin only).

**Expected:** `200 OK` — paginated list with `items` (auditId, entityName, entityId, actionType, oldValue, newValue, changedAt, changedBy, tenantId), `totalCount`, `pageNumber`, `pageSize`, `totalPages`.

---

## 🔟 Quick Checklist

| # | Action | Expected |
|---|--------|----------|
| 1 | POST /auth/login | 200; save token |
| 2 | GET /users/me | 200; permissions present |
| 3 | GET /tenants?pageNumber=1&pageSize=10 | 200; totalCount, items |
| 4 | POST /tenants | 201; save tenantId |
| 5 | GET /tenants/{{TENANT_ID}} | 200; note updatedAt |
| 6 | PUT /tenants/{{TENANT_ID}} (updatedAt from GET or null) | 200 |
| 7 | PATCH /tenants/{{TENANT_ID}}/status | 200 or 400 with details |
| 8 | GET /users, POST /users, GET/PUT/PATCH user | 200/201 as above |
| 9 | GET /user-groups, POST, GET/PUT/PATCH group | 200/201 |
| 10 | GET /roles, POST, GET/PUT/PATCH role | 200/201 |
| 11 | GET /permissions (as System Admin) | 200 |
| 12 | GET /audit-logs | 200 |

---

## References

- **FRD**: `ref_docs/CMMS – User Management Module – FRD 1.pdf`
- **Data model**: `specs/007-user-management-api/data-model.md`
- **Contracts**: `specs/007-user-management-api/contracts/`
- **Seed**: `backend/app/db/init_db.py` — `SYSTEM_EMAIL`, password `SystemPass1!`
