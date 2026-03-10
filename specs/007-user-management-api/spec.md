# Feature Specification: User Management REST API Layer

**Feature Branch**: `007-user-management-api`  
**Created**: 2026-03-08  
**Status**: Draft  
**Input**: User description: "I am building the User Management REST API layer for the CMMS — 5.1 Tenant Management, §5.2 User Management, §5.3 User Group Management, §5.4 Role Management, §5.5 Permission. Phase 3 (auth, JWT, get_current_user, require_permission) is done. Ensure each API aligns with the corresponding FRD section and LDM tables."

## Clarifications

### Session 2026-03-08

- Q: For user, user-group, and role list endpoints, can System Admin list other tenants’ data (e.g. via optional tenantId), or is everyone limited to JWT tenant only? → A: System Admin may list any tenant: optional query param tenantId; when omitted, use JWT tenant; when present and caller is System Admin, return that tenant’s data; Tenant Admin ignores tenantId and always uses JWT tenant.
- Q: When deactivation returns 400 due to dependencies, what must "dependency details" contain? → A: 400 body includes a structured details object with counts or types (e.g. activeUserCount, activeGroupCount for tenant deactivate; activeUserCount for group deactivate; activeGroupCount for role deactivate).
- Q: Should GET audit-logs be implemented in this phase or deferred? → A: In scope: implement GET audit-logs in this phase (pagination + filters; Tenant Admin tenant-scoped, System Admin all).
- Q: Must list responses include total count for pagination? → A: Yes; list responses MUST include total count (or equivalent) so clients can compute totalPages and show accurate pagination.
- Q: For GET-by-id when the entity exists but is outside the caller's scope (e.g. Tenant Admin requests another tenant's user), return 403 or 404? → A: Return 404 so existence of out-of-scope entities is not revealed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Tenant administrators manage tenants (Priority: P1)

Tenant and System administrators need to list, create, view, update, and activate or deactivate tenants. When listing tenants, they see only active tenants by default unless they explicitly request inactive ones. Creating a tenant requires contact and name data; the system generates a unique tenant code. Updating uses optimistic locking; status change is blocked when the tenant has active users, groups, or roles.

**Why this priority**: Tenants are the top-level organizational boundary; all other entities are scoped by tenant. Without tenant APIs, the rest of user management cannot be operated correctly.

**Independent Test**: Call list (default active-only), create with required fields, retrieve by id, update with correct UpdatedAt, attempt status change with and without dependencies; verify permission checks and audit entries.

**Acceptance Scenarios**:

1. **Given** an authenticated user with TENANT_VIEW, **When** they request the tenant list with pagination (pageNumber, pageSize ≤ 100) and optional search and isActive, **Then** they receive a paginated list; when isActive is omitted only active tenants are returned (per FRD §5.1.3).
2. **Given** an authenticated user with TENANT_CREATE, **When** they create a tenant with tenantName, description, primary contact fields and optional secondary contact fields, **Then** the system creates the tenant, generates TenantCode (not supplied in request), returns it in the response, and records TENANT_CREATE in the audit log; duplicate TenantName (case-insensitive) returns 409.
3. **Given** an authenticated user with TENANT_UPDATE, **When** they update a tenant with optional tenantName, description, contact fields and required updatedAt, **Then** the tenant is updated (TenantCode unchanged); UpdatedAt mismatch returns 409.
4. **Given** an authenticated user with TENANT_STATUS, **When** they request status change (activate/deactivate), **Then** deactivation succeeds only when there are no active users, groups, or roles; otherwise 400 with structured details (e.g. activeUserCount, activeGroupCount, activeRoleCount); audit uses TENANT_ACTIVATE / TENANT_DEACTIVATE.

---

### User Story 2 - Administrators manage users within a tenant (Priority: P1)

System and Tenant administrators list users scoped to the tenant, create users (with required password and at least one group), view user details including groups and derived roles, update profile and group assignments, and activate or deactivate users. Email is globally unique; password is validated per FRD §5.0.5 and never stored or logged in plain form.

**Why this priority**: Users are the identity layer; CRUD and status must work with tenant isolation and group-based role inheritance.

**Independent Test**: List users (tenant-scoped, pagination, search, isActive, optional groupId), create user with password and groupIds, get details (groups + derived roles), update (firstName, lastName, groupIds, updatedAt; email immutable), status change; verify 409 on duplicate email and audit (USER_CREATE, USER_UPDATE, USER_ACTIVATE, USER_DEACTIVATE, GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED).

**Acceptance Scenarios**:

1. **Given** an authenticated user with USER_VIEW, **When** they request the user list with pagination, optional search (name/email), isActive, optional groupId, and (for System Admin) optional tenantId, **Then** they receive a paginated list sorted by CreatedAt DESC; Tenant Admin sees only JWT tenant; System Admin sees JWT tenant when tenantId omitted, or the specified tenant’s users when tenantId is provided.
2. **Given** an authenticated user with USER_CREATE, **When** they create a user with firstName, lastName, email, password (validated per FRD §5.0.5), tenantId, and at least one groupId, **Then** the user is created (password hashed; never in logs/audit), TENANT_USERS and USER_GROUP_USERS mappings are created, and audit records USER_CREATE; duplicate email returns 409.
3. **Given** an authenticated user with USER_UPDATE, **When** they update a user (firstName, lastName, groupIds, updatedAt; email immutable), **Then** the user and USER_GROUP_USERS are updated; group add/remove produces GROUP_MEMBER_ADDED / GROUP_MEMBER_REMOVED audit; UpdatedAt mismatch returns 409.
4. **Given** an authenticated user with USER_STATUS, **When** they activate or deactivate a user, **Then** status is updated and USER_ACTIVATE or USER_DEACTIVATE is audited.

---

### User Story 3 - Administrators manage user groups within a tenant (Priority: P2)

Administrators list, create, view, update, and activate or deactivate user groups. Group name is unique per tenant. Deactivation is allowed only when no active users are in the group. Details include roles and user count.

**Why this priority**: Groups are the only way to assign roles to users; group CRUD and status must be correct for RBAC.

**Independent Test**: List (tenant-scoped, pagination, search, isActive), create (groupName, description, optional roleIds), get details (roles + user count), update (groupName, description, roleIds, updatedAt), status change (400 if active users in group); verify GROUP_CREATE, GROUP_UPDATE, GROUP_ACTIVATE, GROUP_DEACTIVATE, GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED in audit.

**Acceptance Scenarios**:

1. **Given** an authenticated user with GROUP_VIEW, **When** they request the user-group list with pagination, optional search and isActive, and (for System Admin) optional tenantId, **Then** they receive a paginated list sorted by CreatedAt DESC; Tenant Admin sees only JWT tenant; System Admin sees JWT tenant when tenantId omitted, or the specified tenant’s groups when tenantId is provided.
2. **Given** an authenticated user with GROUP_CREATE, **When** they create a group with groupName, description, and optional roleIds, **Then** the group is created; duplicate groupName per tenant returns 409.
3. **Given** an authenticated user with GROUP_UPDATE, **When** they update groupName, description, roleIds, and updatedAt, **Then** the group and GROUP_ROLES are updated; UpdatedAt mismatch returns 409.
4. **Given** an authenticated user with GROUP_STATUS, **When** they deactivate a group, **Then** deactivation is rejected with 400 if any active users are in the group; otherwise GROUP_DEACTIVATE is audited.

---

### User Story 4 - Administrators manage roles within a tenant (Priority: P2)

Administrators list, create, view, update, and activate or deactivate roles. Each role has at least one permission. Role name is unique per tenant. Deactivation is allowed only when no active GROUP_ROLES exist. Details include permissions and group count.

**Why this priority**: Roles hold the permission set; role CRUD and status drive what users can do through groups.

**Independent Test**: List (tenant-scoped, pagination, search, isActive), create (roleName, description, permissionIds with at least one), get details (permissions + group count), update (roleName, description, permissionIds, updatedAt; at least one permission), status change (400 if active GROUP_ROLES); invalid/inactive permissionId returns 400; audit ROLE_CREATE, ROLE_UPDATE, ROLE_ACTIVATE, ROLE_DEACTIVATE, ROLE_PERMISSION_ASSIGN, ROLE_PERMISSION_REMOVE.

**Acceptance Scenarios**:

1. **Given** an authenticated user with ROLE_VIEW, **When** they request the role list with pagination, optional search and isActive, and (for System Admin) optional tenantId, **Then** they receive a paginated list sorted by CreatedAt DESC; Tenant Admin sees only JWT tenant; System Admin sees JWT tenant when tenantId omitted, or the specified tenant’s roles when tenantId is provided.
2. **Given** an authenticated user with ROLE_CREATE, **When** they create a role with roleName, description, and at least one permissionId (valid and active), **Then** the role and ROLE_MODULE_PERMISSIONS are created; duplicate roleName returns 409; invalid or inactive permissionId returns 400.
3. **Given** an authenticated user with ROLE_UPDATE, **When** they update roleName, description, permissionIds (at least one), and updatedAt, **Then** the role and ROLE_MODULE_PERMISSIONS are updated; UpdatedAt mismatch returns 409.
4. **Given** an authenticated user with ROLE_STATUS, **When** they deactivate a role, **Then** deactivation is rejected with 400 if any active GROUP_ROLES exist; otherwise ROLE_DEACTIVATE is audited.

---

### User Story 5 - System administrators view the permission catalog (Priority: P3)

Only System Admin (IsSystemUser = true) can list MODULE_PERMISSIONS. The API is read-only (no create/update/delete in this spec). List is paginated with optional search and isActive.

**Why this priority**: Permission catalog is needed to assign permissions to roles; access is restricted to System Admin only.

**Independent Test**: As System Admin, list permissions with pagination and filters; as non–System Admin, receive 403.

**Acceptance Scenarios**:

1. **Given** an authenticated System Admin, **When** they request the permission list with pageNumber, pageSize (max 100), optional search (ModuleName/PermissionKey) and isActive, **Then** they receive a paginated list of MODULE_PERMISSIONS.
2. **Given** an authenticated user who is not a System Admin, **When** they request the permission list, **Then** they receive 403.

---

### User Story 6 - Administrators retrieve audit logs (Priority: P3)

Authorized administrators can retrieve audit logs with pagination and filters (entityName, entityId, actionType, changedBy, startDate, endDate, tenantId). Tenant Admin sees only their tenant’s logs; System Admin sees all (per FRD §5.6.4–5.6.5). 
**Why this priority**: Audit retrieval supports compliance and troubleshooting but can be delivered after core CRUD and status APIs.

**Independent Test**: As Tenant Admin, list audit logs and verify tenant-scoped results; as System Admin, list and verify cross-tenant results; validate pagination and filter behavior.

**Acceptance Scenarios**:

1. **Given** an authenticated Tenant Admin with audit access, **When** they request audit logs with pagination and optional filters, **Then** they receive only entries for their tenant.
2. **Given** an authenticated System Admin, **When** they request audit logs with pagination and optional filters, **Then** they can receive entries across all tenants.

---

### Edge Cases

- Duplicate tenant name (case-insensitive) → 409; TenantCode not in create request; returned in response.
- Tenant status change when active users, groups, or roles exist → 400 with structured details (e.g. activeUserCount, activeGroupCount, activeRoleCount).
- Tenant update with wrong UpdatedAt → 409.
- Duplicate user email (global, case-insensitive) → 409; password never in request/response beyond create, never in logs or audit.
- User update removing all groups → validation error; email immutable on update.
- User details must include groups and derived roles; tenant isolation from JWT. List scope: Tenant Admin sees only JWT tenant; System Admin may pass optional tenantId to list users/groups/roles for that tenant.
- Duplicate group name per tenant → 409; group deactivation with active users in group → 400 with details (e.g. activeUserCount).
- Duplicate role name per tenant → 409; invalid or inactive permissionId on role create/update → 400; role deactivation with active GROUP_ROLES → 400 with details (e.g. activeGroupCount).
- Permission list: non–System Admin → 403; no create/update/delete in this spec.
- All list endpoints: pagination mandatory, default sort CreatedAt DESC; default filters per FRD (e.g. tenants: when isActive omitted, only active). Responses include total count (or equivalent) for pagination.
- Errors: structured body (errorCode, message); 401 auth, 403 permission, 404 not found or out-of-scope (do not reveal existence with 403), 400 validation/dependencies, 409 duplicate or concurrency.
- Audit: LDM canonical ActionType only (e.g. TENANT_CREATE not TENANT_CREATED); EntityName, EntityId, OldValue/NewValue (no password/hash); ChangedBy from JWT; TenantId where applicable.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST expose a versioned REST API base path (e.g. `/api/v1`) for all user management endpoints and enforce authentication (JWT) and authorization (permission keys) on every protected endpoint.
- **FR-002**: The system MUST provide tenant list (GET), create (POST), get by id (GET), update (PUT), and status change (PATCH) APIs aligned with FRD §5.1; TenantCode MUST be system-generated on create and returned in the create response; TenantCode MUST NOT be accepted in request or updated on update. GET by id MUST return 404 when the entity does not exist or is outside the caller's authorized scope (do not reveal existence with 403).
- **FR-003**: Tenant list MUST support mandatory pagination (pageNumber, pageSize; pageSize max 100), optional search by TenantName, and optional isActive; when isActive is omitted, only active tenants MUST be returned (FRD §5.1.3).
- **FR-004**: Tenant create MUST accept tenantName, description, primaryContactName, primaryContactEmail, primaryContactPhone, and optional secondary contact fields; TenantName MUST be unique case-insensitively; duplicate MUST return 409.
- **FR-005**: Tenant update MUST accept optional tenantName, description, contact fields and required updatedAt for optimistic locking; TenantCode MUST be immutable; UpdatedAt mismatch MUST return 409.
- **FR-006**: Tenant status change MUST block deactivation when active users, groups, or roles exist and MUST return 400 with a structured response body (errorCode, message, and details object with counts or types, e.g. activeUserCount, activeGroupCount, activeRoleCount); audit MUST use LDM canonical ActionType: TENANT_CREATE, TENANT_UPDATE, TENANT_ACTIVATE, TENANT_DEACTIVATE.
- **FR-007**: The system MUST enforce permission keys TENANT_VIEW, TENANT_CREATE, TENANT_UPDATE, TENANT_STATUS on the corresponding tenant APIs.
- **FR-008**: The system MUST provide user list (GET), create (POST), get by id (GET), update (PUT), and status change (PATCH) APIs aligned with FRD §5.2; user list MUST be paginated, with optional search (name/email), isActive, and groupId; tenant scope: when optional query param tenantId is omitted, use JWT tenant; when tenantId is provided and caller is System Admin, return that tenant’s users; Tenant Admin MUST ignore tenantId and see only JWT tenant.
- **FR-009**: User create MUST require firstName, lastName, email, password (validated per FRD §5.0.5), tenantId, and at least one groupId; email MUST be globally unique (409 on duplicate); password MUST be hashed before storage and MUST NOT appear in logs, audit OldValue/NewValue, or API responses.
- **FR-010**: User update MUST allow firstName, lastName, groupIds, and updatedAt; email MUST be immutable; UpdatedAt mismatch MUST return 409; audit MUST record GROUP_MEMBER_ADDED and GROUP_MEMBER_REMOVED when group membership changes, using LDM canonical values (not USER_GROUP_ASSIGNED/REMOVED).
- **FR-011**: User get-by-id MUST return details including assigned groups and derived roles; tenant isolation MUST be enforced from JWT. When the user exists but is outside the caller's scope (e.g. another tenant), return 404 (do not reveal existence).
- **FR-012**: The system MUST enforce permission keys USER_VIEW, USER_CREATE, USER_UPDATE, USER_STATUS on the corresponding user APIs and MUST use LDM canonical audit ActionType: USER_CREATE, USER_UPDATE, USER_ACTIVATE, USER_DEACTIVATE, GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED.
- **FR-013**: The system MUST provide user-group list (GET), create (POST), get by id (GET), update (PUT), and status change (PATCH) APIs aligned with FRD §5.3; user-group list tenant scope: optional tenantId for System Admin (same semantics as FR-008); Tenant Admin only JWT tenant; GET by id MUST return 404 when the group is out of scope (do not reveal existence); groupName MUST be unique per tenant (409 on duplicate); deactivation MUST return 400 with structured details (e.g. activeUserCount) if any active users are in the group.
- **FR-014**: User-group details MUST include assigned roles and user count; audit MUST use LDM canonical ActionType: GROUP_CREATE, GROUP_UPDATE, GROUP_ACTIVATE, GROUP_DEACTIVATE, GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED.
- **FR-015**: The system MUST enforce permission keys GROUP_VIEW, GROUP_CREATE, GROUP_UPDATE, GROUP_STATUS on the corresponding user-group APIs.
- **FR-016**: The system MUST provide role list (GET), create (POST), get by id (GET), update (PUT), and status change (PATCH) APIs aligned with FRD §5.4; role list tenant scope: optional tenantId for System Admin (same semantics as FR-008); Tenant Admin only JWT tenant; GET by id MUST return 404 when the role is out of scope (do not reveal existence); roleName MUST be unique per tenant (409 on duplicate); at least one permission MUST be required on create and update; invalid or inactive permissionId MUST return 400; deactivation MUST return 400 with structured details (e.g. activeGroupCount) if any active GROUP_ROLES exist.
- **FR-017**: Role details MUST include assigned permissions and group count; audit MUST use LDM canonical ActionType: ROLE_CREATE, ROLE_UPDATE, ROLE_ACTIVATE, ROLE_DEACTIVATE, ROLE_PERMISSION_ASSIGN, ROLE_PERMISSION_REMOVE.
- **FR-018**: The system MUST enforce permission keys ROLE_VIEW, ROLE_CREATE, ROLE_UPDATE, ROLE_STATUS on the corresponding role APIs.
- **FR-019**: The system MUST provide a read-only permission list API (GET) for MODULE_PERMISSIONS, paginated (pageNumber, pageSize max 100), with optional search (ModuleName/PermissionKey) and isActive; access MUST be restricted to System Admin (IsSystemUser = true); non–System Admin MUST receive 403. No create, update, or delete of permissions in this spec.
- **FR-020**: All list APIs MUST support mandatory pagination and default sort CreatedAt DESC; default filters (e.g. isActive) MUST follow FRD (e.g. tenants: when isActive omitted, return only active). List responses MUST include total count (or equivalent) so clients can compute totalPages and show accurate pagination.
- **FR-021**: The system MUST return structured error responses (e.g. errorCode, message, and optional details) and use 401 for auth failure, 403 for permission denied, 404 for not found, 400 for validation or dependency errors (dependency-blocked deactivation MUST include a details object with counts or types, e.g. activeUserCount, activeGroupCount, activeRoleCount), 409 for duplicate or concurrency conflict.
- **FR-022**: The system MUST write audit records for all create, update, and status-change operations using the LDM canonical ActionType values, EntityName, EntityId, OldValue/NewValue (excluding password/hash), ChangedBy from JWT, and TenantId where applicable.
- **FR-023**: The system MUST provide GET audit-logs with pagination and filters (entityName, entityId, actionType, changedBy, startDate, endDate, tenantId) and MUST apply FRD §5.6.5 access rules (tenant-scoped for Tenant Admin, all for System Admin).

### Key Entities

- **Tenant**: Organizational boundary; attributes include TenantId, TenantName, TenantCode (system-generated), Description, primary/secondary contact fields, IsActive, CreatedAt/UpdatedAt; LDM table TENANTS.
- **User**: Identity; attributes include UserId, FirstName, LastName, Email (global unique), tenant mapping, group memberships, derived roles; LDM tables USERS, TENANT_USERS, USER_GROUP_USERS.
- **User Group**: Tenant-scoped collection of users for role assignment; attributes include UserGroupId, TenantId, GroupName (unique per tenant), Description, IsActive, roles; LDM tables USER_GROUPS, GROUP_ROLES.
- **Role**: Tenant-scoped collection of permissions; attributes include RoleId, TenantId, RoleName (unique per tenant), Description, IsActive, permissions; LDM tables ROLES, ROLE_MODULE_PERMISSIONS.
- **Module Permission**: Global permission catalog; attributes include ModulePermissionId, ModuleName, PermissionName, PermissionKey, Description, IsActive; LDM table MODULE_PERMISSIONS; read-only in this spec.
- **Audit Log**: Immutable record of actions; ActionType (LDM canonical), EntityName, EntityId, OldValue, NewValue, ChangedAt, ChangedBy, TenantId; LDM table AUDIT_LOG.

## API conventions

- All timestamps in request/response are **UTC**. Responses use **ISO 8601** (with **Z** recommended).
- Optimistic locking compares **UpdatedAt** in **normalized form** (UTC, microsecond precision).
- For the role deactivate dependency check, **"active groups"** means groups with **IsActive = true** (per LDM).

## Assumptions

- Phase 3 (authentication, JWT, get_current_user, require_permission) is implemented; this spec builds the User Management REST API layer on top of it.
- All APIs are under a versioned prefix (e.g. `/api/v1`); paths in the spec (e.g. `/api/v1/tenants`) are logical and may be implemented with that prefix.
- Tenant isolation is enforced using tenant context from the JWT; list and create/update scoping follow FRD and LDM.
- Optimistic locking uses UpdatedAt; 409 is returned on mismatch.
- Soft delete is implemented via IsActive; no physical delete of tenants, users, groups, or roles in this spec.
- Password rules follow FRD §5.0.5 (min length, complexity); password is hashed (e.g. bcrypt) and never stored or logged in plain form.
- Audit log table and canonical ActionType values follow the Logical Data Model document; OldValue/NewValue must not contain password or hash.
- SubscriptionPlan and Timezone for tenants are not in API request/response; they are set by the system per existing assumptions.
- Audit log retrieval (GET audit-logs) is in scope for this phase and will be implemented with the other User Management APIs.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Administrators can list, create, view, update, and change status of tenants within 2 seconds per list request under normal load, with correct default active-only behavior and dependency checks on deactivation.
- **SC-002**: Administrators can list, create, view, update, and change status of users within a tenant within 2 seconds per list request under normal load, with tenant isolation and correct group/role visibility in details.
- **SC-003**: Administrators can list, create, view, update, and change status of user groups and roles within 2 seconds per list request, with correct uniqueness and dependency rules (group: no active users to deactivate; role: at least one permission, no active GROUP_ROLES to deactivate).
- **SC-004**: System Admin can list the permission catalog with pagination and filters; non–System Admin receives 403. No permission create/update/delete in this spec.
- **SC-005**: All create, update, and status-change operations produce audit records with LDM canonical ActionType and no sensitive data (e.g. password) in OldValue/NewValue.
- **SC-006**: Duplicate or concurrency conflicts return 409; validation and dependency errors return 400; permission and auth failures return 403/401; responses use a structured error format (e.g. errorCode, message).
- **SC-007**: Authorized users can retrieve paginated, filtered audit logs according to FRD §5.6.4–5.6.5 (tenant-scoped for Tenant Admin, all for System Admin).
