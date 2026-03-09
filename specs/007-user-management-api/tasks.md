# Tasks: User Management REST API Layer

**Feature**: 007-user-management-api  
**Input**: Design documents from `specs/007-user-management-api/`  
**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing. Backend only; no new DB tables (existing LDM). Paths use `backend/app/` and `backend/tests/` per plan.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story (US1–US6) for traceability
- All tasks include exact file paths

## Path Conventions

- **Backend**: `backend/app/api/v1/`, `backend/app/schemas/`, `backend/app/services/`, `backend/app/db/repositories/`
- **Tests**: `backend/tests/api/v1/`, `backend/tests/services/`, `backend/tests/db/repositories/` (mirror app structure)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify structure and add any 007-specific shared code.

- [x] T001 Verify backend structure per plan: `backend/app/api/v1/`, `backend/app/schemas/`, `backend/app/services/`, `backend/app/db/repositories/` exist and existing routers/repos (auth, users/me) are in place
- [x] T002 [P] Add shared pagination response schema (totalCount, pageNumber, pageSize, totalPages, items) in `backend/app/schemas/pagination.py`
- [x] T003 [P] Add shared error response schema (errorCode, message, optional details dict) and dependency-details shape (e.g. activeUserCount, activeGroupCount, activeRoleCount) in `backend/app/schemas/errors.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared utilities and schema patterns all user stories depend on.

**⚠️ CRITICAL**: No user story implementation can begin until this phase is complete.

- [x] T004 Implement TenantCode generation utility (unique, URL-safe; e.g. in `backend/app/utils/tenant_code.py` or service layer) per research.md §1
- [x] T005 Extend audit service (or ensure it supports) LDM canonical ActionTypes for tenants, users, groups, roles (TENANT_CREATE/UPDATE/ACTIVATE/DEACTIVATE, USER_*, GROUP_*, ROLE_*, GROUP_MEMBER_ADDED/REMOVED, ROLE_PERMISSION_ASSIGN/REMOVE) and OldValue/NewValue without password/hash in `backend/app/services/audit_service.py`
- [x] T006 Add require_permission dependency (or verify existing) for TENANT_VIEW, TENANT_CREATE, TENANT_UPDATE, TENANT_STATUS, USER_VIEW, USER_CREATE, USER_UPDATE, USER_STATUS, GROUP_VIEW, GROUP_CREATE, GROUP_UPDATE, GROUP_STATUS, ROLE_VIEW, ROLE_CREATE, ROLE_UPDATE, ROLE_STATUS in `backend/app/core/dependencies.py` or permissions module
- [x] T007 Add helper to resolve list tenant scope (JWT tenant_id vs optional tenantId for System Admin; Tenant Admin ignores tenantId) for use in user/group/role list services in `backend/app/core/dependencies.py` or `backend/app/utils/scope.py`

**Checkpoint**: Foundation ready — user story implementation can begin.

---

## Phase 3: User Story 1 — Tenant administrators manage tenants (Priority: P1) — MVP

**Goal**: List, create, get, update, and status-change tenants with TenantCode system-generated, default active-only list, optimistic locking, 404 for out-of-scope GET, 400 with structured dependency details on deactivation block.

**Independent Test**: Call GET /api/v1/tenants (default active-only), POST create, GET by id, PUT with updatedAt, PATCH status with/without dependencies; verify TENANT_* permissions and audit entries (TENANT_CREATE, TENANT_UPDATE, TENANT_ACTIVATE, TENANT_DEACTIVATE).

### Implementation for User Story 1

- [x] T008 [P] [US1] Add tenant request/response schemas (create, update, status, list item, detail) and validation (tenantName max 150, unique case-insensitive; contact fields; no tenantCode in request) in `backend/app/schemas/tenant.py`
- [x] T009 [US1] Extend tenant repository: list with pagination, totalCount, search by tenantName, isActive filter (omit = active only), default sort CreatedAt DESC; get_by_id; create returning tenantCode; update with optimistic lock; check tenant name unique case-insensitive in `backend/app/db/repositories/tenant.py`
- [x] T010 [US1] Add tenant service: list (pagination, search, isActive), create (generate TenantCode, set SubscriptionPlan/Timezone defaults), get_by_id (404 if not found or out-of-scope for Tenant Admin), update (TenantCode immutable, 409 on UpdatedAt mismatch), status (deactivation: check active users/groups/roles; 400 with details activeUserCount, activeGroupCount, activeRoleCount; audit TENANT_ACTIVATE/DEACTIVATE) in `backend/app/services/tenant_service.py`
- [x] T011 [US1] Add dependency-check helpers (count active users, user_groups, roles for a tenant) used by tenant service in `backend/app/db/repositories/tenant.py` or tenant_service
- [x] T012 [US1] Implement tenants router: GET /tenants (TENANT_VIEW), POST /tenants (TENANT_CREATE), GET /tenants/{tenantId} (TENANT_VIEW, 404 out-of-scope), PUT /tenants/{tenantId} (TENANT_UPDATE), PATCH /tenants/{tenantId}/status (TENANT_STATUS) in `backend/app/api/v1/tenants.py`
- [x] T013 [US1] Register tenants router under /api/v1 in `backend/app/api/v1/__init__.py`
- [x] T014 [P] [US1] Add API tests for tenant list, create, get, update, status (permission, 409, 400 with details, 404) in `backend/tests/api/v1/test_tenants.py`

**Checkpoint**: User Story 1 complete; tenant APIs testable independently.

---

## Phase 4: User Story 2 — Administrators manage users within a tenant (Priority: P1)

**Goal**: List (tenant-scoped, optional tenantId for System Admin), create (password hashed, tenant_users + user_group_users), get (groups + derived roles), update (email immutable, groupIds; audit GROUP_MEMBER_ADDED/REMOVED), status; 404 for out-of-scope GET; list response totalCount.

**Independent Test**: List with/without tenantId (System Admin), create user with password and groupIds, get details (groups + derived roles), update groupIds, status; 409 duplicate email; audit USER_*, GROUP_MEMBER_*.

### Implementation for User Story 2

- [x] T015 [P] [US2] Add user management request/response schemas (create with password, update without email, list item, detail with groups and derivedRoles), validation (password FRD §5.0.5, email unique, at least one groupId) in `backend/app/schemas/user_mgmt.py` (or extend `backend/app/schemas/auth.py` / separate file)
- [x] T016 [US2] Extend user repository: list by tenant (optional tenantId for scope), pagination + totalCount, search name/email, isActive, groupId filter; get_by_id with groups and derived roles; create user + tenant_users + user_group_users in `backend/app/db/repositories/user.py` and `backend/app/db/repositories/tenant_user.py`, `backend/app/db/repositories/user_group_user.py`
- [x] T017 [US2] Add user management service: list (resolve tenant scope via T007 helper), create (hash password, create user + tenant_users + user_group_users, audit USER_CREATE), get_by_id (404 if out of scope), update (email immutable; sync user_group_users; audit USER_UPDATE and GROUP_MEMBER_ADDED/REMOVED), status (audit USER_ACTIVATE/DEACTIVATE) in `backend/app/services/user_service.py` (or user_management_service.py)
- [x] T018 [US2] Implement users CRUD router: GET /users (USER_VIEW, tenantId optional), POST /users (USER_CREATE), GET /users/{userId} (USER_VIEW, 404 out-of-scope), PUT /users/{userId} (USER_UPDATE), PATCH /users/{userId}/status (USER_STATUS) in `backend/app/api/v1/users.py` (extend existing or add routes; keep GET /users/me from 006)
- [x] T019 [P] [US2] Add API tests for user list (tenantId scope), create, get, update, status, 409 email, 404 out-of-scope in `backend/tests/api/v1/test_users_mgmt.py`

**Checkpoint**: User Story 2 complete; user CRUD and list testable independently.

---

## Phase 5: User Story 3 — Administrators manage user groups within a tenant (Priority: P2)

**Goal**: List (tenant-scoped, optional tenantId for System Admin), create (optional roleIds), get (roles + user count), update (roleIds), status (400 with activeUserCount if active users in group); 404 out-of-scope GET; totalCount in list.

**Independent Test**: List, create with roleIds, get details (roles + user count), update roleIds, status (400 when group has active users); audit GROUP_*.

### Implementation for User Story 3

- [x] T020 [P] [US3] Add user group request/response schemas (create, update, list item, detail with roles and userCount) in `backend/app/schemas/user_group.py`
- [x] T021 [US3] Extend user_group and group_role repositories: list by tenant with pagination/totalCount, search, isActive, optional tenantId scope; get_by_id with roles and user count; create/update group_roles in `backend/app/db/repositories/user_group.py` and `backend/app/db/repositories/group_role.py`
- [x] T022 [US3] Add user group service: list (tenant scope), create (groupName unique per tenant, 409), get_by_id (404 out-of-scope), update (409 UpdatedAt), status (deactivation: 400 with activeUserCount if any active user_group_users; audit GROUP_ACTIVATE/DEACTIVATE) in `backend/app/services/user_group_service.py`
- [x] T023 [US3] Implement user-groups router: GET /user-groups, POST /user-groups, GET /user-groups/{groupId}, PUT /user-groups/{groupId}, PATCH /user-groups/{groupId}/status with GROUP_* permissions in `backend/app/api/v1/user_groups.py`
- [x] T024 [US3] Register user_groups router in `backend/app/api/v1/__init__.py`
- [x] T025 [P] [US3] Add API tests for user group list, create, get, update, status (400 dependency), 404 out-of-scope in `backend/tests/api/v1/test_user_groups.py`

**Checkpoint**: User Story 3 complete; user group APIs testable independently.

---

## Phase 6: User Story 4 — Administrators manage roles within a tenant (Priority: P2)

**Goal**: List (tenant-scoped, optional tenantId), create (permissionIds at least one; 400 invalid/inactive), get (permissions + group count), update (at least one permission), status (400 with activeGroupCount if active GROUP_ROLES); 404 out-of-scope GET; totalCount in list.

**Independent Test**: List, create with permissionIds, get details, update permissionIds, status (400 when role has active group_roles); audit ROLE_*, ROLE_PERMISSION_*.

### Implementation for User Story 4

- [x] T026 [P] [US4] Add role request/response schemas (create, update, list item, detail with permissions and groupCount) in `backend/app/schemas/role.py`
- [x] T027 [US4] Extend role and role_module_permission repositories: list by tenant with pagination/totalCount, search, isActive, optional tenantId; get_by_id with permissions and group count; create/update role_module_permissions; validate permissionIds exist and are active in `backend/app/db/repositories/role.py` and `backend/app/db/repositories/role_module_permission.py`
- [x] T028 [US4] Add role service: list (tenant scope), create (roleName unique per tenant, at least one valid active permissionId, 400 invalid/inactive), get_by_id (404 out-of-scope), update (409, at least one permission), status (400 with activeGroupCount if active group_roles; audit ROLE_ACTIVATE/DEACTIVATE) in `backend/app/services/role_service.py`
- [x] T029 [US4] Implement roles router: GET /roles, POST /roles, GET /roles/{roleId}, PUT /roles/{roleId}, PATCH /roles/{roleId}/status with ROLE_* permissions in `backend/app/api/v1/roles.py`
- [x] T030 [US4] Register roles router in `backend/app/api/v1/__init__.py`
- [x] T031 [P] [US4] Add API tests for role list, create, get, update, status (400 invalid permission, 400 dependency), 404 out-of-scope in `backend/tests/api/v1/test_roles.py`

**Checkpoint**: User Story 4 complete; role APIs testable independently.

---

## Phase 7: User Story 5 — System administrators view the permission catalog (Priority: P3)

**Goal**: GET /permissions paginated (totalCount), search ModuleName/PermissionKey, isActive; System Admin only (IsSystemUser = true) → 403 otherwise. Read-only.

**Independent Test**: As System Admin list permissions; as non–System Admin receive 403.

### Implementation for User Story 5

- [x] T032 [P] [US5] Add permission list response schema (list item, paginated with totalCount) in `backend/app/schemas/permission.py`
- [x] T033 [US5] Extend module_permission repository: list with pagination, totalCount, search (moduleName, permissionKey), isActive in `backend/app/db/repositories/module_permission.py`
- [x] T034 [US5] Add permission list service (or use repo from router): list permissions; caller must be System Admin (enforce in router) in `backend/app/services/permission_service.py` or inline in router
- [x] T035 [US5] Implement permissions router: GET /permissions (System Admin only: check is_system_user from JWT; 403 otherwise) in `backend/app/api/v1/permissions.py`
- [x] T036 [US5] Register permissions router in `backend/app/api/v1/__init__.py`
- [x] T037 [P] [US5] Add API tests for GET /permissions (200 as System Admin, 403 as non–System Admin) in `backend/tests/api/v1/test_permissions.py`

**Checkpoint**: User Story 5 complete; permission list testable independently.

---

## Phase 8: User Story 6 — Administrators retrieve audit logs (Priority: P3)

**Goal**: GET /audit-logs paginated (totalCount), filters entityName, entityId, actionType, changedBy, startDate, endDate, tenantId; Tenant Admin tenant-scoped, System Admin all (per FRD §5.6.5).

**Independent Test**: Tenant Admin gets only their tenant’s logs; System Admin gets all or filtered by tenantId; pagination and filters work.

### Implementation for User Story 6

- [x] T038 [P] [US6] Add audit log list request/response schemas (query params: pageNumber, pageSize, entityName, entityId, actionType, changedBy, startDate, endDate, tenantId; response with items, totalCount) in `backend/app/schemas/audit.py`
- [x] T039 [US6] Add or extend audit_log repository: list with pagination, totalCount, filters (entityName, entityId, actionType, changedBy, startDate, endDate, tenantId); tenant-scope for Tenant Admin in `backend/app/db/repositories/audit_log.py` (create if not exists)
- [x] T040 [US6] Add audit log list service: resolve scope (Tenant Admin = JWT tenant_id only; System Admin = all or filter by tenantId) in `backend/app/services/audit_service.py` or new `backend/app/services/audit_log_service.py`
- [x] T041 [US6] Implement audit-logs router: GET /audit-logs (authorized admin; tenant-scoped for Tenant Admin, all for System Admin) in `backend/app/api/v1/audit_logs.py`
- [x] T042 [US6] Register audit_logs router in `backend/app/api/v1/__init__.py`
- [x] T043 [P] [US6] Add API tests for GET /audit-logs (tenant-scoped vs System Admin, pagination, filters) in `backend/tests/api/v1/test_audit_logs.py`

**Checkpoint**: User Story 6 complete; audit log retrieval testable independently.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Wire-up, validation, and quality.

- [x] T044 Ensure all list endpoints return response with totalCount (and pageNumber, pageSize, totalPages) per FR-020; verify in tenants, users, user_groups, roles, permissions, audit_logs
- [x] T045 Ensure all GET-by-id (tenant, user, user_group, role) return 404 when entity is out of caller’s scope (never 403 to avoid revealing existence)
- [x] T046 Ensure all 400 dependency-blocked deactivation responses include structured details (e.g. activeUserCount, activeGroupCount, activeRoleCount) per FR-021
- [x] T047 Regenerate OpenAPI schema and run backend smoke test (start server, hit /docs); document any manual quickstart steps in `specs/007-user-management-api/quickstart.md` if needed
- [x] T048 Run quickstart.md validation: list tenants, create tenant, list users, create user, list groups, create group, list roles, create role, list permissions (as System Admin), list audit-logs

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 — BLOCKS all user stories.
- **Phase 3 (US1 Tenants)**: Depends on Phase 2 — MVP.
- **Phase 4 (US2 Users)**: Depends on Phase 2; may use tenant service/repo for scope.
- **Phase 5 (US3 User groups)**: Depends on Phase 2; uses existing user_group, group_role repos.
- **Phase 6 (US4 Roles)**: Depends on Phase 2; uses existing role, role_module_permission, module_permission.
- **Phase 7 (US5 Permissions)**: Depends on Phase 2; read-only list.
- **Phase 8 (US6 Audit logs)**: Depends on Phase 2; uses audit_log repo and scope helper.
- **Phase 9 (Polish)**: Depends on Phases 3–8 complete.

### User Story Dependencies

- **US1 (P1)**: After Phase 2 only — no other story required.
- **US2 (P1)**: After Phase 2; tenant repo exists (no US1 required for US2 list/create).
- **US3 (P2)**: After Phase 2; user_group and group_role repos exist.
- **US4 (P2)**: After Phase 2; role and role_module_permission repos exist.
- **US5 (P3)**: After Phase 2; module_permission repo exists.
- **US6 (P3)**: After Phase 2; audit_log table and scope helper.

### Within Each User Story

- Schemas (and repo extensions) before service; service before router; router before tests.
- Parallel: schema files [P], test files [P] after implementation.

### Parallel Opportunities

- T002, T003 (Phase 1) can run in parallel.
- T008, T014 (US1 schemas and tests) can run in parallel with each other after T010–T013.
- T015, T019 (US2 schemas and tests); T020, T025 (US3); T026, T031 (US4); T032, T037 (US5); T038, T043 (US6) — same pattern.
- After Phase 2, US1–US6 can be implemented in parallel by different developers (US1 first recommended for MVP).

---

## Parallel Example: User Story 1

```text
# After T007 (scope helper) and T004–T006 (TenantCode, audit, permissions):
T008: Add tenant schemas in backend/app/schemas/tenant.py
T009: Extend tenant repo in backend/app/db/repositories/tenant.py
# Then sequentially: T010 (service), T011 (dependency check), T012 (router), T013 (register), T014 (tests)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup).
2. Complete Phase 2 (Foundational).
3. Complete Phase 3 (User Story 1 — Tenants).
4. **STOP and VALIDATE**: Test tenant list, create, get, update, status per quickstart.
5. Deploy/demo if ready.

### Incremental Delivery

1. Phase 1 + 2 → foundation ready.
2. Add US1 (Tenants) → test independently → MVP.
3. Add US2 (Users) → test independently.
4. Add US3 (User groups) → US4 (Roles) → US5 (Permissions) → US6 (Audit logs) in order or in parallel.
5. Phase 9 (Polish) last.

### Parallel Team Strategy

- Team completes Phase 1 + 2 together.
- Then: Dev A — US1; Dev B — US2; Dev C — US3; etc., or sequence P1 → P2 → P3.

---

## Notes

- [P] = different files, no dependency on same-phase incomplete tasks.
- [USn] = task belongs to User Story n for traceability.
- No new DB tables; use existing models and repositories (extend only).
- Password never in audit OldValue/NewValue or logs; TenantCode never in create request.
- All list responses must include totalCount per spec clarification.
