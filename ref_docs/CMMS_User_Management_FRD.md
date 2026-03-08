# CMMS – User Management Module
# Functional Requirement Document (FRD)

## Contents

1. [Introduction](#1-introduction)
   - 1.1 Purpose of the Document
   - 1.2 Scope
2. [System Overview](#2-system-overview)
   - 2.1 Module Overview
   - 2.2 Role-Based Access Model
   - 2.3 Data Model Reference
3. [Assumptions](#3-assumptions)
4. [Constraints](#4-constraints)
5. [Non-Functional Requirements](#5-non-functional-requirements)
   - 5.0 Authentication and Authorization
   - 5.1 Tenant Management
   - 5.2 User Management
   - 5.3 User Group Management
   - 5.4 Role Management
   - 5.5 Permission Management
   - 5.6 Audit Logging
6. [Non-Functional Requirements](#6-non-functional-requirements)
   - 6.1 Performance
   - 6.2 Security
   - 6.3 Audit Logging
   - 6.4 Scalability
7. [Definitions](#7-definitions)
8. [Dependencies](#8-dependencies)
9. [Exit Criteria for FRD Sign-Off](#9-exit-criteria-for-frd-sign-off)

---

## 1. Introduction

### 1.1 Purpose of the Document

This document defines the functional requirements for the User Management module of the CMMS system.

It describes:
- System behavior
- Screen-level requirements
- Business validations
- API contracts
- Permission logic
- Error handling
- Edge cases

This document serves as the primary reference for:
- Development Team
- QA Team
- Product Owners
- Stakeholders

### 1.2 Scope

The scope of this document includes functional specifications for:
1. Tenant Management
2. User Management
3. User Group Management
4. Role Management
5. Permission Matrix

This document covers:
- CRUD operations
- Role-based access control
- Data validation rules
- API definitions
- Business rules
- Dependency constraints

This document does not cover:
- UI design (pixel-level details)
- Infrastructure configuration
- External identity provider implementation details (Okta integration is referenced only functionally)

Authentication may be handled either through an external identity provider (Okta) or the internal authentication mechanism provided by the CMMS platform.

For Phase-1 implementation, the system will support internal username/password authentication. Future phases may integrate external identity providers such as Okta.

---

## 2. System Overview

### 2.1 Module Overview

The User Management module enables:
- Multi-tenant management
- Role-based access control
- Group-based role inheritance
- Permission-based screen visibility
- Secure user lifecycle management

The system follows a Tenant-Isolated Architecture, where:
- Data is scoped by TenantId
- Access is controlled via roles and permissions
- Users inherit roles through User Groups

The system supports secure authentication through an internal login mechanism in Phase-1, with planned support for external identity providers such as Okta in later phases.

### 2.2 Role-Based Access Model

The system implements permission enforcement using the following structure:

```
User
→ USER_GROUP_USERS
→ GROUP_ROLES
→ ROLE_MODULE_PERMISSIONS
→ MODULE_PERMISSIONS
```

**Key Rule:**
- Users cannot be directly assigned roles.
- Roles are assigned only through User Groups.

All permission checks must be enforced at API level (not only UI level).

### 2.3 Data Model Reference

The data model for this module has been finalized and frozen.

The module is built on the following tables:
1. TENANTS
2. USERS
3. USER_PREFERENCES
4. TENANT_USERS
5. USER_GROUPS
6. USER_GROUP_USERS
7. ROLES
8. GROUP_ROLES
9. MODULE_PERMISSIONS
10. ROLE_MODULE_PERMISSIONS
11. AUDIT_LOG
12. REFRESH_TOKENS

> **Note:** USER_PREFERENCES (item 3) is included in the data model but is out of scope for this FRD release. The table exists in the database and the schema is frozen, but no API, screen, or business rule is defined here. USER_PREFERENCES will be covered in a future FRD under the User Profile Management module.

Refer to the ER Diagram and Logical Data Model document published on Confluence. No structural changes are allowed without change approval.

---

## 3. Assumptions

1. Authentication is handled by the system's own JWT-based auth service. Users authenticate via `POST /api/auth/login` with email and password. The system issues a signed JWT (access token) and a refresh token. Okta integration is deferred; the OktaUserId field in the USERS table is retained as nullable for future re-integration.
2. Email is globally unique across the system.
3. Soft delete mechanism is implemented using IsActive flag.
4. Role assignment is indirect via User Groups only.
5. All APIs are secured using JWT-based authentication.
6. Audit logging is mandatory for all create/update/status change actions.
7. SubscriptionPlan and Timezone are not exposed via the API in this release. SubscriptionPlan defaults to 'Basic' and Timezone defaults to 'UTC'; both are set by the system on tenant creation and are not accepted in request bodies.
8. TenantCode is system-generated on create. The caller does not supply it. The backend generates a unique code and returns it in the create response. TenantCode cannot be modified after creation.
9. API paths in this document (e.g. `/api/auth/login`, `/api/tenants`) are logical. Implementations may use a versioned prefix (e.g. `/api/v1`) for all endpoints; the contract (method, path suffix, request body, response) remains as specified.

---

## 4. Constraints

1. Tenant isolation must be strictly enforced at API level.
2. Deactivation rules must validate dependent mappings.
3. Duplicate validation must return HTTP 409.
4. Pagination must be server-side.
5. All list APIs must support filtering.
6. Concurrency control must use UpdatedAt (optimistic locking).

---

## 5. Non-Functional Requirements

### 5.0 Authentication and Authorization

#### 5.0.1 Overview

The CMMS User Management module implements secure authentication and role-based authorization for all system users.

- Authentication verifies the identity of the user during login.
- Authorization determines the actions the user is allowed to perform within the system.

The system follows a Tenant-Isolated Role-Based Access Control (RBAC) model, where:
- Users authenticate using system-managed credentials
- Each user belongs to one or more tenants
- Users inherit roles through User Groups
- Roles determine permissions assigned to modules and actions

All permission checks must be enforced at API level.

#### 5.0.2 Actors

| Actor | Description |
|-------|-------------|
| System Admin | Platform-level administrator with full access across all tenants |
| Tenant Admin | Administrator responsible for managing users, groups, roles, and permissions within their tenant |
| Standard User | End user who accesses system features based on assigned roles |

#### 5.0.3 Authentication Mechanism

In Phase 1, the system will implement internal authentication using email and password.

Users authenticate using:
- Email Address
- Password

Upon successful authentication:
- The system generates a JWT access token
- The token is used for authorization in all subsequent API calls

Future versions of the system may integrate with an external identity provider (Okta).

#### 5.0.4 Login Process

Authentication follows the process below:
1. User enters Email and Password
2. System validates credentials
3. If credentials are valid:
   - System generates a JWT token
   - User tenant associations are loaded
4. Token is returned to the client
5. Client includes the token in all API requests

Authorization is validated using the permission model.

#### 5.0.5 Password Security Rules

- Password must be hashed using bcrypt or Argon2
- Password must never be stored in plain text
- Minimum password length = 8 characters
- Password must include:
  - 1 uppercase
  - 1 lowercase
  - 1 number
  - 1 special character

#### 5.0.6 Account Lock Rules

If login fails:
- 5 failed attempts → Account locked for 15 minutes

#### 5.0.7 Audit Logging

The following authentication events must be logged:
- Successful login
- Failed login attempt
- User logout
- Password Change

Audit logs must capture:
- UserId
- Timestamp
- ActionType
- IP address (optional)

#### 5.0.8 Screen: Login

**Description**

User signs in with email and password; system returns a JWT access token (and optionally a refresh token).

**API**
- `POST /api/auth/login` (implementation may use e.g. `/api/v1/auth/login` per Assumption 9)

**Request Body**
```json
{
  "email": "user@example.com",
  "password": "plaintext password"
}
```

**Response (200)**
```json
{
  "access_token": "JWT string",
  "refresh_token": "opaque or JWT string",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Validations**
- Email required; valid format.
- Password required.
- User must exist and IsActive = true; otherwise 401.
- Tenant the user is mapped to must be active; otherwise 403.

**Business Rules**
- Access token claims: `sub` (UserId), `email`, `tenant_id` (primary tenant), `is_system_user`, `permissions` (derived permission keys), `exp`.
- `LastLoginAt` in USERS is updated on successful login.
- Failed login MUST NOT reveal whether email or password is wrong (generic 401 message).
- After 5 failed attempts, account locked for 15 minutes (per 5.0.6).

**Error Handling**
- Invalid credentials → `401 { "errorCode": "AUTH_INVALID_CREDENTIALS", "message": "Invalid email or password." }`
- Inactive user → 401 (same generic message; do not expose account status).
- Inactive tenant → 403.

**Audit log:**
- ActionType `USER_LOGIN`, EntityName `USER`, EntityId = UserId

#### 5.0.9 Screen: Logout

**API**
- `POST /api/auth/logout`

**Request Body**
```json
{ "refresh_token": "string" }
```

**Business Rules**
- Refresh token is revoked (deleted or marked invalid).
- Access token remains valid until expiry (stateless).
- Response: 204 No Content.

**Audit log:**
- ActionType `USER_LOGOUT`, EntityName `USER`, EntityId = UserId

#### 5.0.10 Screen: Change Password

**API**
- `POST /api/auth/change-password`

**Request Body**
```json
{
  "currentPassword": "string",
  "newPassword": "string"
}
```

**Validations**
- Current password must match.
- New password per 5.0.5 (length, complexity).
- User must be authenticated.

**Business Rules**
- Password hash updated; `PasswordUpdatedAt` set.
- Optional: invalidate existing refresh tokens.

**Audit log:**
- ActionType `USER_PASSWORD_CHANGE`, EntityName `USER`, EntityId = UserId. OldValue and NewValue must NOT contain password or hash.

#### 5.0.11 Token Refresh

**API**
- `POST /api/auth/refresh`

**Request Body**
```json
{ "refresh_token": "string" }
```

**Response (200)**

Same shape as login (`new access_token`, `refresh_token`, `expires_in`).

**Business Rules**
- Refresh token validated against the REFRESH_TOKENS table using `TokenHash` (SHA-256 hash of the incoming token).
- Old refresh token invalidated on use (rotation) — `IsRevoked` set to TRUE and `RevokedAt` set to current UTC timestamp.
- A new refresh token record is inserted with a new `TokenHash` and `ExpiresAt`.
- Expired or unknown token → 401.
- Revoked token (IsRevoked = TRUE) → 401.

**Data Model Note — REFRESH_TOKENS Table**

Token rotation is implemented via the REFRESH_TOKENS table. Key column behavior:

| Column | Behavior |
|--------|----------|
| TokenHash | SHA-256 hash of the issued refresh token; never plaintext. Used to look up the token on every refresh and logout request. |
| ExpiresAt | UTC expiry timestamp set at token issuance. Tokens past this timestamp are treated as expired regardless of IsRevoked. |
| IsRevoked | Set to TRUE when the token is consumed (rotation) or when the user logs out. Default FALSE. |
| RevokedAt | Set to current UTC timestamp at the moment of revocation. NULL until revoked. |

On logout (`POST /api/auth/logout`), the submitted refresh token is looked up by TokenHash, and IsRevoked is set to TRUE with RevokedAt recorded. The access token remains valid until its natural expiry (stateless).

#### 5.0.12 Permission Keys

- No module permission keys for login/logout (unauthenticated or bearer-only endpoints).
- Change password and refresh require a valid access token (and optionally specific permission if you introduce one).

#### 5.0.13 Edge Cases

1. Login for inactive user → 401 (generic message).
2. Login for user mapped to inactive tenant → 403.
3. Refresh with already-used (rotated) token → 401.
4. JWT missing required claim (`tenant_id`, `sub`) → 401.
5. Change password with wrong current password → 401.
6. Deactivate tenant/user after token issuance: token valid until expiry; next login or permission check reflects current state.

#### 5.0.14 Non-Functional

- Passwords and hashes MUST NOT appear in logs, audit snapshots (OldValue/NewValue), or API responses.
- All APIs must support structured error response format (e.g. `errorCode`, `message`).

---

### 5.1 Tenant Management

#### 5.1.1 Overview

The Tenant Management module enables creation and lifecycle management of Tenants within the CMMS system.

- A Tenant represents a logical organizational boundary.
- All users, roles, groups, and permissions are scoped to a Tenant.
- Tenant data must be fully isolated using TenantId.

#### 5.1.2 Actors

- System Admin – Full CRUD access
- Tenant Admin – View & Update own tenant only
- Other Users – No access

#### 5.1.3 Screen: Tenant List

**Description**
- Displays paginated list of Tenants.

**API**
- `GET /api/tenants`

**Query Parameters**

| Parameter | Required |
|-----------|----------|
| pageNumber | required |
| pageSize | required |
| search | optional – search by Tenant Name |
| isActive | optional |

**Response Fields**

| Field | Type | Description |
|-------|------|-------------|
| TenantId | GUID | Unique identifier |
| TenantName | string | Name of tenant |
| TenantCode | string | Unique system code |
| IsActive | boolean | Status |
| CreatedAt | datetime | Creation timestamp |
| CreatedBy | string | Creator |
| UpdatedAt | datetime | Last updated timestamp |
| UpdatedBy | string | Last updater |

**Validations**
- Pagination mandatory
- pageSize max limit = 100
- Tenant isolation enforced
- Unauthorized → 403
- Invalid token → 401

**Business Rules**
- When isActive filter is not provided, only active tenants (IsActive = true) are returned by default. To include inactive tenants, pass `isActive=false` explicitly.
- Sorting default: CreatedAt DESC
- System Admin receives all tenants (no isolation filter applied).
- Tenant Admin receives only the tenant matching their JWT tenant context (effectively one result).

#### 5.1.4 Screen: Create Tenant

**API**
- `POST /api/tenants` (implementation may expose under versioned prefix e.g. `/api/v1/tenants`)

**Request Body**
```json
{
  "tenantName": "ABC Manufacturing",
  "description": "Optional description",
  "primaryContactName": "John Doe",
  "primaryContactEmail": "john.doe@abcmfg.com",
  "primaryContactPhone": "+1-555-000-1234",
  "secondaryContactName": "Jane Doe",
  "secondaryContactEmail": "jane.doe@abcmfg.com",
  "secondaryContactPhone": "+1-555-000-5678"
}
```
Do not send TenantCode; the system generates it and returns it in the response (Assumption 8).

**Validations**
- TenantName required (max 150 chars)
- Trim leading/trailing spaces
- Special characters allowed except: `< > { }`
- primaryContactName required (max 150 chars)
- primaryContactEmail required (valid email format)
- primaryContactPhone required (max 30 chars)
- secondaryContactName optional (max 150 chars)
- secondaryContactEmail optional (valid email format)
- secondaryContactPhone optional (max 30 chars)

**Error Handling**
- Duplicate Name/Code → 409
- Invalid Data → 400
- Unauthorized → 403

**Business Rules**
- IsActive = true by default
- CreatedAt auto-generated
- CreatedBy derived from JWT
- Audit log entry mandatory

#### 5.1.5 Screen: Update Tenant

**API**
- `PUT /api/tenants/{tenantId}`

**Request Body**
```json
{
  "tenantName": "Updated Name",
  "description": "Updated description",
  "updatedAt": "2026-02-23T10:10:00Z",
  "primaryContactName": "John Doe",
  "primaryContactEmail": "john.doe@abcmfg.com",
  "primaryContactPhone": "+1-555-000-1234",
  "secondaryContactName": "Jane Doe",
  "secondaryContactEmail": "jane.doe@abcmfg.com",
  "secondaryContactPhone": "+1-555-000-5678"
}
```

**Validations**
- Tenant must exist
- Tenant must belong to authorized scope
- UpdatedAt required for optimistic locking
- Concurrency check – If mismatch → 409 Conflict
- Duplicate name validation
- All contact fields optional on update
- primaryContactEmail valid email format if provided
- secondaryContactEmail valid email format if provided
- tenantName max 150 chars if provided
- Special characters not allowed in tenantName: `< > {}` if provided

**Business Rules**
- TenantCode cannot be modified
- UpdatedAt & UpdatedBy auto updated
- Audit log required

#### 5.1.6 Activate / Deactivate Tenant

**API**
- `PATCH /api/tenants/{tenantId}/status`

**Request**
```json
{
  "isActive": false,
  "updatedAt": "2026-02-23T10:10:00Z"
}
```

**Business Rules**
- Deactivation allowed only if:
  - No active users exist under tenant
  - No active user groups exist
  - No active roles exist
- If dependencies exist → Return 400 with dependency details.

**Response Codes**
- Success → 200
- Dependency exists → 400
- Concurrency conflict → 409

> **Note:** TENANT_USERS.IsActive is NOT modified when a tenant is deactivated. The pre-condition check ("no active users") is evaluated as: no USERS with IsActive = TRUE mapped to this tenant via TENANT_USERS. Mapping records are preserved for reactivation.

#### 5.1.7 Get Tenant Details

**API**
- `GET /api/tenants/{tenantId}`

**Behavior**
- Returns full tenant details
- Returns 404 if not found
- Enforces permission check

#### 5.1.8 Permission Keys

| Action | Permission Key |
|--------|---------------|
| View Tenant | TENANT_VIEW |
| Create Tenant | TENANT_CREATE |
| Update Tenant | TENANT_UPDATE |
| Change Status | TENANT_STATUS |

Permission must be validated at API level.

#### 5.1.9 Audit Logging Requirements

Log for:
- Create
- Update
- Status Change

Additional fields:
- **ActionType** — use canonical values: `TENANT_CREATE` / `TENANT_UPDATE` / `TENANT_ACTIVATE` / `TENANT_DEACTIVATE`
- EntityName = `"TENANT"`
- EntityId = TenantId
- OldValue (JSON snapshot)
- NewValue (JSON snapshot)

#### 5.1.10 Edge Cases

1. Attempt to create tenant with same name but different case → considered duplicate.
2. Attempt to deactivate already inactive tenant → return 200 (idempotent).
3. Delete request not allowed (no physical delete).
4. Large number of tenants → pagination required.
5. JWT missing TenantId claim → reject request.

#### 5.1.11 Non-Functional Enforcement Specific to Tenant Module

- Index required on:
  - TenantName
  - TenantCode
  - IsActive
- API response time < 2 seconds for 1,000 tenants.
- All APIs must support structured error response format:
```json
{
  "errorCode": "TENANT_DUPLICATE",
  "message": "Tenant name already exists."
}
```

---

### 5.2 User Management

#### 5.2.1 Overview

The User Management module enables lifecycle management of system users within a Tenant.

Users are authenticated using the CMMS internal authentication mechanism based on email and password. Authentication credentials are securely stored using hashed passwords. Future versions of the system may integrate with external identity providers such as Okta.

Users are authenticated via the system's own JWT auth service using email and password. This module manages application-level user configuration, tenant mapping, group assignment, and activation status.

**Key Rules:**
- Email is globally unique across the system.
- Users cannot be assigned roles directly.
- Roles are inherited through User Groups only.
- All users must be mapped to at least one Tenant.
- Soft delete is implemented using IsActive flag.

#### 5.2.2 Actors

- System Admin – Full access across tenants
- Tenant Admin – Manage users within own tenant
- Other Users – No access

#### 5.2.3 Screen: User List

**Description**
- Displays paginated list of users within the selected Tenant.

**API**
- `GET /api/users`

**Query Parameters**

| Parameter | Required |
|-----------|----------|
| pageNumber | required |
| pageSize | required |
| search | optional – name or email |
| isActive | optional |
| groupId | optional |

**Response Fields**

| Field | Type |
|-------|------|
| UserId | GUID |
| FirstName | string |
| LastName | string |
| Email | string |
| IsActive | boolean |
| TenantId | GUID |
| CreatedAt | datetime |
| UpdatedAt | datetime |

**Validations**
- Pagination mandatory
- pageSize max limit = 100
- Tenant isolation enforced
- Unauthorized → 403
- Invalid token → 401

**Business Rules**
- Users displayed only within logged-in Tenant scope.
- Default sorting: CreatedAt DESC.

#### 5.2.4 Screen: Create User

**API**
- `POST /api/users`

**Request Body**
```json
{
  "firstName": "John",
  "lastName": "Doe",
  "email": "john.doe@company.com",
  "password": "string (min 8 chars, at least 1 uppercase, 1 digit, 1 special char)",
  "tenantId": "GUID",
  "groupIds": ["GUID1", "GUID2"]
}
```

**Validations**
- FirstName required (max 100 chars)
- LastName optional (max 100 chars if provided)
- Email required (valid email format)
- Email must be globally unique
- TenantId required
- At least one User Group must be assigned
- groupIds must belong to same Tenant
- Trim whitespace from all string inputs

**Error Handling**
- Duplicate email → 409
- Invalid data → 400
- Unauthorized → 403

**Business Rules**
- User record created in USERS table
- Mapping created in TENANT_USERS
- Mapping created in USER_GROUP_USERS
- IsActive = true by default
- CreatedAt & CreatedBy auto generated
- Audit log entry mandatory
- Password received in plaintext; must be hashed using bcrypt before storage. Plaintext password must never appear in logs, audit records, or API responses.
- User profile fields (JobTitle, PhoneNumber, StreetAddress, City, State, Country, PostalCode) are out of scope for this spec. These columns exist in the USERS table and will remain null until a future profile management spec exposes them.

#### 5.2.5 Screen: Update User

**API**
- `PUT /api/users/{userId}`

**Request Body**
```json
{
  "firstName": "Updated",
  "lastName": "Name",
  "groupIds": ["GUID1"],
  "updatedAt": "2026-02-23T10:10:00Z"
}
```

**Validations**
- User must exist
- User must belong to authorized Tenant
- UpdatedAt required (optimistic locking)
- groupIds must belong to same Tenant
- At least one group must remain assigned

**Business Rules**
- Email cannot be modified
- Group reassignment updates USER_GROUP_USERS
- UpdatedAt & UpdatedBy auto updated; Audit log required

**Concurrency Rule**
- If UpdatedAt mismatch → 409 Conflict

#### 5.2.6 Activate / Deactivate User

**API**
- `PATCH /api/users/{userId}/status`

**Request**
```json
{
  "isActive": false,
  "updatedAt": "2026-02-23T10:10:00Z"
}
```

**Business Rules**
- Deactivation does not delete mappings
- User cannot login if IsActive = false
- If already inactive → return 200 (idempotent)

**Response Codes**
- Success → 200
- Concurrency conflict → 409
- Unauthorized → 403

> **Note:** TENANT_USERS.IsActive is NOT modified when a user is deactivated. User access is blocked via USERS.IsActive = FALSE. The mapping record is preserved so tenant association is restored automatically on user reactivation.

#### 5.2.7 Get User Details

**API**
- `GET /api/users/{userId}`

**Behavior**
- Returns full user profile
- Returns assigned groups
- Returns derived roles (read-only)
- Returns 404 if not found
- Enforces permission check
- Response includes all user profile fields including IsSystemUser (read-only; cannot be set via this API).

#### 5.2.8 Permission Keys

| Action | Permission Key |
|--------|---------------|
| View User | USER_VIEW |
| Create User | USER_CREATE |
| Update User | USER_UPDATE |
| Change Status | USER_STATUS |

Permission must be validated at API level.

#### 5.2.9 Audit Logging Requirements

Log for:
- Create User
- Update User
- Status Change
- Group Assignment Changes

Audit fields required:
- EntityName = `"USER"`
- EntityId = UserId
- **ActionType** — use canonical values: `USER_CREATE` / `USER_UPDATE` / `USER_ACTIVATE` / `USER_DEACTIVATE` / `GROUP_MEMBER_ADDED` / `GROUP_MEMBER_REMOVED`
- OldValue (JSON snapshot)
- NewValue (JSON snapshot)
- CreatedAt
- CreatedBy

#### 5.2.10 Edge Cases

1. Attempt to create user with existing email (case insensitive) → 409.
2. Removing all groups during update → validation error.
3. Deactivating user already inactive → return 200.
4. Cross-tenant group assignment attempt → reject request.
5. Missing TenantId in JWT → reject request.

#### 5.2.11 Non-Functional Enforcement Specific to User Module

- Index required on:
  - Email
  - TenantId
  - IsActive
- API response time < 2 seconds for 10,000 users.
- Server-side pagination mandatory.
- Structured error response required.

---

### 5.3 User Group Management

#### 5.3.1 Overview

The User Group Management module enables creation and management of User Groups within a Tenant.

User Groups are logical collections of users used for role inheritance. Roles cannot be assigned directly to users. Roles are assigned to User Groups, and users inherit permissions through group membership.

**Key Rules:**
- User Groups are Tenant-scoped.
- A User Group can have multiple Roles.
- A User can belong to multiple User Groups.
- Deactivation must validate dependencies.
- Soft delete is implemented using IsActive flag.

#### 5.3.2 Actors

- System Admin – Full access across tenants
- Tenant Admin – Manage groups within own tenant
- Other Users – No access

#### 5.3.3 Screen: User Group List

**Description**
- Displays paginated list of User Groups within selected Tenant.

**API**
- `GET /api/user-groups`

**Query Parameters**

| Parameter | Required |
|-----------|----------|
| pageNumber | required |
| pageSize | required |
| search | optional – group name |
| isActive | optional |

**Response Fields**

| Field | Type |
|-------|------|
| GroupId | GUID |
| GroupName | string |
| Description | string |
| IsActive | boolean |
| CreatedAt | datetime |
| UpdatedAt | datetime |

**Validations**
- Pagination mandatory
- pageSize max limit = 100
- Tenant isolation enforced
- Unauthorized → 403
- Invalid token → 401

**Business Rules**
- Only groups within logged-in Tenant are returned.
- Default sorting: CreatedAt DESC.

#### 5.3.4 Screen: Create User Group

**API**
- `POST /api/user-groups`

**Request Body**
```json
{
  "groupName": "Maintenance Team",
  "description": "Handles maintenance activities",
  "roleIds": ["GUID1", "GUID2"]
}
```

**Validations**
- GroupName required (max 150 chars)
- GroupName must be unique within Tenant
- roleIds optional during creation
- If provided, roleIds must belong to same Tenant
- Trim leading/trailing spaces

**Error Handling**
- Duplicate group name → 409
- Invalid data → 400
- Unauthorized → 403

**Business Rules**
- IsActive = true by default
- GROUP_ROLES entries created if roleIds provided
- CreatedAt & CreatedBy auto-generated
- Audit log entry mandatory

#### 5.3.5 Screen: Update User Group

**API**
- `PUT /api/user-groups/{groupId}`

**Request Body**
```json
{
  "groupName": "Updated Group Name",
  "description": "Updated description",
  "roleIds": ["GUID1"],
  "updatedAt": "2026-02-23T10:10:00Z"
}
```

**Validations**
- Group must exist
- Group must belong to authorized Tenant
- UpdatedAt required (optimistic locking)
- Duplicate group name validation within Tenant
- roleIds must belong to same Tenant

**Business Rules**
- Updating roleIds replaces existing GROUP_ROLES mappings
- UpdatedAt & UpdatedBy auto-updated
- Audit log required

**Concurrency Rule**
- If UpdatedAt mismatch → 409 Conflict

#### 5.3.6 Activate / Deactivate User Group

**API**
- `PATCH /api/user-groups/{groupId}/status`

**Request**
```json
{
  "isActive": false,
  "updatedAt": "2026-02-23T10:10:00Z"
}
```

**Business Rules**
- Deactivation allowed only if:
  - No active users are mapped in USER_GROUP_USERS
- If dependencies exist → Return 400 with dependency details.

**Additional Rules**
- Deactivating group removes effective permissions from users (no physical deletion).
- If already inactive → return 200 (idempotent).

**Response Codes**
- Success → 200
- Dependency exists → 400
- Concurrency conflict → 409

> **Note:** GROUP_ROLES.IsActive is NOT modified when a group or role is deactivated. Permission exclusion is handled by the derived permission calculation (5.5.6) which skips records where UserGroup.IsActive = FALSE or Role.IsActive = FALSE.

#### 5.3.7 Get User Group Details

**API**
- `GET /api/user-groups/{groupId}`

**Behavior**
- Returns group details, and assigned roles
- Returns user count (derived)
- Returns 404 if not found
- Enforces permission check

#### 5.3.8 Permission Keys

| Action | Permission Key |
|--------|---------------|
| View Group | GROUP_VIEW |
| Create Group | GROUP_CREATE |
| Update Group | GROUP_UPDATE |
| Change Status | GROUP_STATUS |

Permission must be validated at API level.

#### 5.3.9 Audit Logging Requirements

Log for:
- Create Group
- Update Group
- Status Change
- Role Assignment Changes

Audit fields required:
- EntityName = `"USER_GROUP"`
- EntityId = GroupId
- **ActionType** — use canonical values: `GROUP_CREATE` / `GROUP_UPDATE` / `GROUP_ACTIVATE` / `GROUP_DEACTIVATE` / `GROUP_MEMBER_ADDED` / `GROUP_MEMBER_REMOVED`
- OldValue (JSON snapshot)
- NewValue (JSON snapshot)
- CreatedAt
- CreatedBy

#### 5.3.10 Edge Cases

- Attempt to create duplicate group name within same Tenant → 409.
- Same group name allowed across different tenants.
- Attempt to assign role from different Tenant → reject request.
- Deactivating group with active users → 400.
- Removing all roles from group is allowed (group exists without roles).
- Missing TenantId in JWT → reject request.

#### 5.3.11 Non-Functional Enforcement Specific to Group Module

- Index required on:
  - GroupName
  - TenantId
  - IsActive
- API response time < 2 seconds under normal load.
- Server-side pagination mandatory.
- Structured error response required.

---

### 5.4 Role Management

#### 5.4.1 Overview

The Role Management module enables creation and management of Roles within a Tenant.

A Role represents a collection of permissions. Roles are assigned to User Groups only. Users inherit permissions through group-role mapping.

**Key Rules:**
- Roles are Tenant-scoped.
- Roles cannot be assigned directly to Users.
- A Role can have multiple module permissions.
- Soft delete is implemented using IsActive flag.
- Deactivation must validate dependencies.

#### 5.4.2 Actors

- System Admin – Full access across tenants
- Tenant Admin – Manage roles within own tenant
- Other Users – No access

#### 5.4.3 Screen: Role List

**Description**
- Displays paginated list of Roles within selected Tenant.

**API**
- `GET /api/roles`

**Query Parameters**

| Parameter | Required |
|-----------|----------|
| pageNumber | required |
| pageSize | required |
| search | optional – role name |
| isActive | optional |

**Response Fields**

| Field | Type |
|-------|------|
| RoleId | GUID |
| RoleName | string |
| Description | string |
| IsActive | boolean |
| CreatedAt | datetime |
| UpdatedAt | datetime |

**Validations**
- Pagination mandatory
- pageSize max limit = 100
- Tenant isolation enforced
- Unauthorized → 403
- Invalid token → 401

**Business Rules**
- Only roles within logged-in Tenant are returned.
- Default sorting: CreatedAt DESC.

#### 5.4.4 Screen: Create Role

**API**
- `POST /api/roles`

**Request Body**
```json
{
  "roleName": "Maintenance Supervisor",
  "description": "Full maintenance access",
  "permissionIds": ["GUID1", "GUID2"]
}
```

**Validations**
- RoleName required (max 150 chars)
- RoleName must be unique within Tenant
- permissionIds required (at least one permission)
- permissionIds must exist in MODULE_PERMISSIONS
- Trim leading/trailing spaces

**Error Handling**
- Duplicate role name → 409
- Invalid data → 400
- Unauthorized → 403

**Business Rules**
- IsActive = true by default
- ROLE_MODULE_PERMISSIONS entries created
- CreatedAt & CreatedBy auto-generated
- Audit log entry mandatory

#### 5.4.5 Screen: Update Role

**API**
- `PUT /api/roles/{roleId}`

**Request Body**
```json
{
  "roleName": "Updated Role Name",
  "description": "Updated description",
  "permissionIds": ["GUID1"],
  "updatedAt": "2026-02-23T10:10:00Z"
}
```

**Validations**
- Role must exist
- Role must belong to authorized Tenant
- UpdatedAt required (optimistic locking)
- Duplicate role name validation within Tenant
- permissionIds must exist in MODULE_PERMISSIONS

**Business Rules**
- Updating permissionIds replaces existing ROLE_MODULE_PERMISSIONS mappings
- UpdatedAt & UpdatedBy auto-updated
- Audit log required

**Concurrency Rule**
- If UpdatedAt mismatch → 409 Conflict

#### 5.4.6 Activate / Deactivate Role

**API**
- `PATCH /api/roles/{roleId}/status`

**Request**
```json
{
  "isActive": false,
  "updatedAt": "2026-02-23T10:10:00Z"
}
```

**Business Rules**
- Deactivation allowed only if:
  - No active GROUP_ROLES mapping exists
- If dependencies exist → Return 400 with dependency details.

**Additional Rules**
- Deactivating role removes effective permissions from users (no physical deletion).
- If already inactive → return 200 (idempotent).

**Response Codes**
- Success → 200
- Dependency exists → 400
- Concurrency conflict → 409

> **Note:** GROUP_ROLES.IsActive is NOT modified when a role is deactivated. Permission exclusion is handled by the derived permission calculation (5.5.6) which skips records where Role.IsActive = FALSE.

#### 5.4.7 Get Role Details

**API**
- `GET /api/roles/{roleId}`

**Behavior**
- Returns role details
- Returns assigned permissions
- Returns group count (derived)
- Returns 404 if not found
- Enforces permission check

#### 5.4.8 Permission Keys

| Action | Permission Key |
|--------|---------------|
| View Role | ROLE_VIEW |
| Create Role | ROLE_CREATE |
| Update Role | ROLE_UPDATE |
| Change Status | ROLE_STATUS |

Permission must be validated at API level.

#### 5.4.9 Audit Logging Requirements

Log for:
- Create Role
- Update Role
- Status Change
- Permission Assignment Changes

Audit fields required:
- EntityName = `"ROLE"`
- EntityId = RoleId
- **ActionType** — use canonical values: `ROLE_CREATE` / `ROLE_UPDATE` / `ROLE_ACTIVATE` / `ROLE_DEACTIVATE` / `ROLE_PERMISSION_ASSIGN` / `ROLE_PERMISSION_REMOVE`
- OldValue (JSON snapshot)
- NewValue (JSON snapshot)
- CreatedAt
- CreatedBy

#### 5.4.10 Edge Cases

- Attempt to create duplicate role name within same Tenant → 409.
- Same role name allowed across different tenants.
- Attempt to assign invalid permissionId → reject request.
- Deactivating role mapped to active group → 400.
- Removing all permissions from role is not allowed.
- Missing TenantId in JWT → reject request.

#### 5.4.11 Non-Functional Enforcement Specific to Role Module

- Index required on:
  - RoleName
  - TenantId
  - IsActive
- API response time < 2 seconds under normal load.
- Server-side pagination mandatory.
- Structured error response required.

---

### 5.5 Permission Management

#### 5.5.1 Overview

The Permission Management module defines the system-wide Role-Based Access Control (RBAC) framework used to enforce module-level and action-level access across the application.

- Permissions are maintained in the global master table MODULE_PERMISSIONS.
- Permissions are assigned only to Roles (refer Section 5.4 Role Management).
- Users inherit permissions indirectly through User Groups and Roles within their respective Tenant.

**Permission Evaluation Flow**
```
User
→ USER_GROUP_USERS
→ GROUP_ROLES
→ ROLES
→ ROLE_MODULE_PERMISSIONS
→ MODULE_PERMISSIONS
```

**Key Principles**
- Permissions cannot be directly assigned to Users.
- Permissions cannot be directly assigned to User Groups.
- Permissions are assigned only to Roles.
- Permission assignment occurs only during Role Creation and Role Update (Section 5.4).
- MODULE_PERMISSIONS is a global system catalog shared across all Tenants.
- MODULE_PERMISSIONS does NOT contain TenantId.
- Only System Admin (IsSystemUser = TRUE) can create, update, activate, or deactivate permissions.
- All permission checks must be enforced at API level.
- UI visibility must be dynamically controlled using PermissionKey.

#### 5.5.2 Permission Structure

Permissions are stored in the MODULE_PERMISSIONS table with the following structure:

| Field | Type | Notes |
|-------|------|-------|
| ModulePermissionId | UUID | Primary Key |
| ModuleName | VARCHAR(100) | NOT NULL |
| PermissionName | VARCHAR(50) | NOT NULL |
| PermissionKey | VARCHAR(150) | UNIQUE, NOT NULL |
| Description | TEXT | Optional |
| IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| CreatedAt | TIMESTAMP (UTC) | NOT NULL |
| CreatedBy | UUID | FK → Users.UserId |
| UpdatedAt | TIMESTAMP | NULL |
| UpdatedBy | UUID | FK → Users.UserId |

**Constraints**
- UNIQUE (ModuleName, PermissionName)
- UNIQUE (PermissionKey)

**PermissionKey Rules**
- Must be globally unique.
- Must follow format: `UPPER(ModuleName) + '_' + UPPER(PermissionName)`
- Examples: `USER_CREATE`, `USER_VIEW`, `TENANT_UPDATE`
- PermissionKey cannot be modified after creation.

#### 5.5.3 Permission Enforcement Rules

1. JWT validation must occur before permission validation.
2. All protected APIs must validate required PermissionKey before executing business logic.
3. If permission validation fails → HTTP 403.
4. If token is expired or invalid → HTTP 401.
5. Permission checks must not rely solely on UI restrictions.
6. Only active records must be considered during permission evaluation:
   - Tenant.IsActive = TRUE
   - User.IsActive = TRUE
   - UserGroup.IsActive = TRUE
   - Role.IsActive = TRUE
   - MODULE_PERMISSIONS.IsActive = TRUE

#### 5.5.4 Screen: Permission List

**Description**
- Displays list of system-level permissions.
- Accessible only to System Admin.
- Tenant Admin and other users must receive HTTP 403.

**API**
- `GET /api/permissions`

**Query Parameters**

| Parameter | Required |
|-----------|----------|
| pageNumber | required |
| pageSize | required, max 100 |
| search | optional – ModuleName or PermissionKey |
| isActive | optional |

**Response Fields**
- ModulePermissionId
- ModuleName
- PermissionName
- PermissionKey
- Description
- IsActive
- CreatedAt
- CreatedBy
- UpdatedAt
- UpdatedBy

**Business Rules**
- Permissions are global master data.
- Only System Admin can create permissions.
- Only System Admin can update permission description or status.
- Permissions cannot be physically deleted.
- Deactivated permissions cannot be assigned to Roles.

#### 5.5.5 Permission Assignment (Role-Permission Mapping)

Permissions are assigned only during:
- Role Creation (Section 5.4.4)
- Role Update (Section 5.4.5)

**Mapping Table:** ROLE_MODULE_PERMISSIONS

Structure:
- RoleId – FK → ROLES.RoleId
- ModulePermissionId – FK → MODULE_PERMISSIONS.ModulePermissionId
- UNIQUE (RoleId, ModulePermissionId)

**Business Rules**
1. At least one active permission must be assigned to a Role.
2. Duplicate permission assignment within same Role is not allowed.
3. Permission must exist in MODULE_PERMISSIONS.
4. Permission must be active.
5. Cross-tenant role-permission mapping is not allowed.
6. All mapping operations must execute within a DB transaction.

#### 5.5.6 Derived Permission Calculation

Effective permissions for a User are calculated as:
- All active permissions
- From all active Roles
- Mapped through all active User Groups
- Within the active Tenant

**Rules**
- If User inactive → no access.
- If UserGroup inactive → its roles ignored.
- If Role inactive → its permissions ignored.
- If Permission inactive → ignored.
- Duplicate inherited permissions evaluated once.

> TENANT_USERS.IsActive = TRUE must also be satisfied. This allows explicit removal of a user from a tenant (without globally deactivating the user) to be respected in permission evaluation.

> ROLE_MODULE_PERMISSIONS.IsActive = TRUE must be satisfied for a permission to be included in evaluation. This allows a specific role-permission mapping to be deactivated independently without affecting the role or permission globally.

#### 5.5.7 Audit Logging Requirements

Audit logging required for:
- Permission creation
- Permission update
- Permission activation/deactivation
- Role-Permission assignment changes

**Audit Fields**
- EntityName = `"MODULE_PERMISSION"` or `"ROLE_MODULE_PERMISSION"`
- EntityId
- **ActionType** — use canonical values: `PERMISSION_CREATE` / `PERMISSION_UPDATE` / `PERMISSION_ACTIVATE` / `PERMISSION_DEACTIVATE` / `ROLE_PERMISSION_ASSIGN` / `ROLE_PERMISSION_REMOVE`
- OldValue (JSON snapshot)
- NewValue (JSON snapshot)
- CreatedAt
- CreatedBy

#### 5.5.8 Edge Cases

- User in multiple groups inheriting same permission → evaluated once.
- Removing role from group immediately removes inherited permissions.
- Deactivating permission immediately revokes access system-wide.
- Attempt to assign inactive permission → 400.
- Attempt to modify PermissionKey → 400.
- Cross-tenant permission inheritance not allowed.

#### 5.5.9 Non-Functional Enforcement Specific to Permission Management

- Index required on:
  - PermissionKey
  - ModuleName
  - IsActive
- Permission validation must not exceed 50ms per request.
- Permission evaluation must be optimized using caching.
- Cache invalidation required when:
  - Role updated
  - Permission status changed
  - Group-role mapping changed
- Structured error response required:
```json
{
  "errorCode": "PERMISSION_DENIED",
  "message": "You do not have required permission."
}
```

---

### 5.6 Audit Logging

Audit Logging captures and stores a historical record of all critical system actions performed within the User Management module. The purpose of audit logging is to ensure traceability, accountability, and security across tenant and system-level operations.

All significant changes to core entities must generate an audit record that captures both the previous state and the updated state of the entity.

Audit logs are stored in a centralized AUDIT_LOGS table and are maintained for monitoring, troubleshooting, and compliance purposes.

**Key Principles:**
- Every create, update, activation, or deactivation action must be recorded.
- Audit logs must capture both the old value and new value whenever applicable.
- All audit entries must record the user who performed the action.
- Audit timestamps must be stored in UTC.
- Audit logging must occur at the API service layer after successful database transaction.
- Audit logs must not be editable or deletable through application interfaces.

#### 5.6.2 Audit Log Structure

Audit logs are stored in the AUDIT_LOGS table.

Each audit entry must contain the following attributes:

| Field | Type | Notes |
|-------|------|-------|
| AuditId | UUID | Primary Key, system generated |
| EntityName | string | Name of the entity affected (e.g., TENANT, USER, USER_GROUP, ROLE, ROLE_MODULE_PERMISSION) |
| EntityId | UUID | UUID of the entity record affected |
| ActionType | string | Operation performed. Must be one of the canonical ActionType values defined in the Logical Data Model. |
| OldValue | JSON | JSON snapshot of the entity before modification (NULL for CREATE operations) |
| NewValue | JSON | JSON snapshot of the entity after modification (NULL for DELETE operations) |
| ChangedBy | UUID | FK referencing Users.UserId who performed the action |
| ChangedAt | TIMESTAMP | UTC timestamp when the action occurred |
| TenantId | UUID | FK referencing Tenants.TenantId for tenant-scoped entities |

**Notes:**
- OldValue and NewValue must store the entire entity snapshot in JSON format.
- System-level entities that are not tenant-specific may store TenantId as NULL.
- The audit log table must be append-only.

#### 5.6.3 Audit Events

Audit entries must be generated for the following operations within the User Management module.

**Tenant Events**
- Tenant creation
- Tenant information update
- Tenant activation
- Tenant deactivation

**User Events**
- User creation
- User profile update
- User activation
- User deactivation
- User login
- User logout
- User password change

**User Group Events**
- User group creation
- User group update
- User group activation
- User group deactivation

**User Group Membership Events**
- User added to user group
- User removed from user group

**Role Events**
- Role creation
- Role update
- Role activation
- Role deactivation

**Role Permission Events**
- Permission assigned to role
- Permission removed from role

**Permission Management Events (System/Tenant Admin Only)**
- Permission creation
- Permission activation
- Permission deactivation
- Permission metadata update

#### 5.6.4 API: Retrieve Audit Logs

**API Endpoint**
- `GET /api/audit-logs`

**Query Parameters**

| Parameter | Required |
|-----------|----------|
| pageNumber | required |
| pageSize | required |
| entityName | optional |
| entityId | optional |
| actionType | optional |
| changedBy | optional |
| startDate | optional |
| endDate | optional |
| tenantId | optional |

**Response Fields**
- AuditId
- EntityName
- EntityId
- ActionType
- OldValue
- NewValue
- ChangedBy
- ChangedAt
- TenantId

**Validation Rules**
- Pagination is mandatory.
- pageSize must not exceed 100 records per request.
- Invalid authentication token → return HTTP 401.
- Unauthorized access → return HTTP 403.

#### 5.6.5 Audit Log Access Rules

Access to audit logs must be restricted based on user permissions.

**Rules:**
- Only authorized administrative roles may access audit logs.
- Tenant-level administrators may view logs only for their tenant.
- System administrators may view logs across all tenants.
- Users must not be able to modify or delete audit records.

#### 5.6.6 Edge Cases

- Multiple updates to the same entity must generate separate audit records.
- If a transaction fails or is rolled back, no audit entry must be recorded.
- Concurrent updates must generate independent audit entries with accurate timestamps.
- System-generated actions must record the acting user as the system user.

#### 5.6.7 Non-Functional Enforcement Specific to Audit Logging

- Audit log writes must not increase API response time by more than 20 ms.
- Indexes must be created on the following columns (mentioned in Logical Data Model):
  - EntityName
  - EntityId
  - TenantId
  - ChangedAt
- Audit logs must be immutable once written.
- Audit logs must support efficient querying for investigation and monitoring.
- Audit data must be retained according to system data retention policies.

---

## 6. Non-Functional Requirements

### 6.1 Performance

- List APIs must respond within 2 seconds under normal load.
- Server-side pagination mandatory.
- Indexing must be applied on:
  - Email
  - TenantId
  - RoleId
  - IsActive
  - GroupId

### 6.2 Security

- All APIs must validate permission keys.
- Data must be scoped by TenantId.
- Unauthorized access must return 403.
- Token validation must return 401 if expired.
- All passwords MUST be hashed using bcrypt before storage. Plaintext passwords MUST NOT appear in logs, audit records, or API responses.
- Access tokens should have a short TTL (15–60 minutes). Refresh tokens must be rotated on every use.
- REFRESH_TOKENS table stores only the SHA-256 hash of each refresh token, never the plaintext.

### 6.3 Audit Logging

The system must log:
- Create operations
- Update operations
- Status changes
- Role assignment changes
- Group assignment changes

Audit fields required:
- CreatedAt
- CreatedBy
- UpdatedAt
- UpdatedBy

### 6.4 Scalability

The system must support:
- 10,000+ users
- 1,000+ tenants
- Large role-permission matrices

Indexes defined in the Logical Data Model must be implemented.

---

## 7. Definitions

| Term | Definition |
|------|------------|
| Tenant | Logical organizational boundary within the system |
| User | Authenticated system identity |
| User Group | Logical grouping of users used for role inheritance |
| Role | Collection of permissions |
| Permission | Action-level system access control |
| Soft Delete | Deactivation using IsActive flag instead of physical deletion |
| Tenant Isolation | Data access restricted by TenantId |

---

## 8. Dependencies

- Own JWT Authentication Service (`POST /api/auth/login`, `POST /api/auth/refresh`) — see Auth Module spec
- Database layer implementation
- Permission seeding (MODULE_PERMISSIONS master data)

---

## 9. Exit Criteria for FRD Sign-Off

The FRD will be considered complete when:
- All 5 screens are documented.
- All APIs are defined.
- All validations are written.
- All business rules are captured.
- All edge cases are listed.
- Stakeholder approval is obtained.
