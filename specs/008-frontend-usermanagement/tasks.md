# Tasks: CMMS User Management Frontend (Login, Shell, Dashboard, Entity Screens)

**Input**: Design documents from `specs/008-frontend-usermanagement/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**References**:  
- **Design**: [Figma Make](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`). Use get_design_context and get_screenshot when implementing each screen.  
- **007 API contracts**: `specs/007-user-management-api/contracts/` (tenants-api.md, users-api.md, user-groups-api.md, roles-api.md, permissions-api.md, audit-logs-api.md).  
- **UpdatedAt rules**: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md` — send updatedAt from last GET or **null** on PUT and PATCH status for tenants, users, user-groups, roles.

**Tests**: E2E tasks in Polish phase (Playwright). No per-story test tasks unless added later.

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story (US1–US5)
- Include exact file paths in descriptions

## Path Conventions

- **Frontend**: `frontend/src/` (contexts, components, pages, routes, lib, hooks, utils), `frontend/src/client/` (generated), `frontend/tests/` (Playwright)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Ensure client, assets, and folder structure are ready for implementation.

- [x] T001 Ensure generated API client exists in frontend/src/client/ (run scripts/generate-client.sh or .ps1 with backend OpenAPI); verify auth and 007 endpoints are present per specs/008-frontend-usermanagement/contracts/api-dependencies.md
- [x] T002 [P] Copy or link logo assets from ref_docs/svg/ (e.g. perceptiv.svg, perceptiv-icon.svg) into frontend/src/assets/ or frontend/public/ for branding per spec FR-011
- [x] T003 [P] Create folder structure under frontend/src/ per plan: pages/ (login, platform, usermanagement subfolders), components/layout/, components/shared/, contexts/, routes/ (or route files as per TanStack Router convention)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Auth context and routing so all user stories can assume authenticated user and route guards.

**CRITICAL**: No user story UI work can begin until this phase is complete.

- [x] T004 Implement auth context in frontend/src/contexts/AuthContext.tsx: login (POST /api/v1/auth/login), store access_token in memory, fetch current user (GET /api/v1/users/me) after login and on app load when token present, derive role label from is_system_user and permissions, logout (POST /api/v1/auth/logout, clear token, redirect to /login); expose user, permissions, roleLabel, login, logout, isAuthenticated
- [x] T005 Configure generated API client to attach Authorization Bearer from auth context (e.g. frontend/src/lib/api-client.ts or client instance with request interceptor in frontend/src/) so all requests use token when logged in
- [x] T006 Define TanStack Router route tree in frontend/src/routes/: public /login; protected /platform, /usermanagement (redirect to /usermanagement/dashboard), /usermanagement/dashboard, /usermanagement/tenants, /usermanagement/users, /usermanagement/groups, /usermanagement/roles, /usermanagement/permissions, /usermanagement/audit-logs and detail routes (tenants/$tenantId, users/$userId, groups/$groupId, roles/$roleId) per specs/008-frontend-usermanagement/contracts/frontend-routes.md
- [x] T007 Implement route guard: unauthenticated user on any protected route redirects to /login (e.g. in router beforeLoad or layout)
- [x] T008 Implement route guard: Standard User (no User Management access) on any /usermanagement/* redirects to /platform or shows 403; use permissions or role from auth context per spec FR-008

**Checkpoint**: Foundation ready — login, token, current user, and route guards work; user story implementation can begin.

---

## Phase 3: User Story 1 - Authenticated Login and Redirect (Priority: P1) — MVP

**Goal**: User can sign in with email and password; session stored; redirect to platform hub; User Management card visible only to admins; Standard User sees three Coming Soon cards.

**Independent Test**: Load /login, enter valid credentials, confirm redirect to /platform with module cards; as System Admin or Tenant Admin click User Management and reach /usermanagement/dashboard; as Standard User confirm User Management card is not shown.

### Implementation for User Story 1

- [x] T009 [US1] Implement login page at frontend/src/pages/LoginPage.tsx (or route component): email and password fields, Sign In button; call auth context login(); on success redirect to /platform; on 401 show generic message (no account-status disclosure); no demo credentials box; no role selector; branding via logo from frontend/src/assets/ or public/; layout per Figma Make and .specify/memory/design-system.md
- [x] T010 [US1] Replace or remove any "Sign up" link on login with "Contact your administrator" (or remove) per spec FR-005 in frontend/src/pages/LoginPage.tsx
- [x] T011 [US1] Ensure authenticated user opening /login is redirected to /platform (e.g. in route or login page) in frontend/src/routes/ or frontend/src/pages/LoginPage.tsx

**Checkpoint**: User Story 1 testable — login, redirect to platform, role-based card visibility (platform hub content is US2; this story covers login + redirect only; platform page placeholder can show cards for US2).

---

## Phase 4: User Story 2 - Platform Hub and User Management Shell (Priority: P1)

**Goal**: Platform hub with four cards (User Management for admins with Manage + metrics; three Coming Soon); User Management shell with sidebar, header, tenant selector (System Admin), user menu, Back to Platform.

**Independent Test**: Log in as System Admin, Tenant Admin, Standard User; verify platform hub cards per role; enter User Management (admins only); verify sidebar nav by permission, tenant selector, user menu, Back to Platform, Sign Out.

### Implementation for User Story 2

- [x] T012 [US2] Implement platform hub page at frontend/src/pages/PlatformHubPage.tsx: four module cards per Figma Make — User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications; User Management card visible only when user is System Admin or Tenant Admin (use auth context); "Manage" button navigates to /usermanagement/dashboard; show real metrics on User Management card (e.g. from GET /api/v1/tenants count or /users/me) per data-model.md; greeting "Welcome back, {name}" from current user
- [x] T013 [US2] Implement "Coming Soon" treatment for Asset Monitoring, Reports and Analytics, Alerts and Notifications cards in frontend/src/pages/PlatformHubPage.tsx: grey action button and "Coming Soon" pill/badge per Figma Make design (reference get_design_context for PlatformDashboard)
- [x] T014 [US2] Implement User Management shell layout in frontend/src/components/layout/UserManagementShell.tsx: navy sidebar (#0d1f3c or design-system primary), header 64px, breadcrumbs, scrollable content area; sidebar nav entries Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs with visibility by permission from auth context (TENANT_VIEW, USER_VIEW, GROUP_VIEW, ROLE_VIEW, System Admin for Permissions); no "Demo Mode" toggle; "Back to Platform" link to /platform; logo from frontend/src/assets/
- [x] T015 [US2] Add tenant selector in User Management shell header (frontend/src/components/layout/UserManagementShell.tsx or header component): visible only for System Admin; populate with GET /api/v1/tenants via generated client; store selected tenant in context or state for scoping list APIs
- [x] T016 [US2] Add user menu in User Management shell header: display current user name, email, role label (from auth context); Sign Out calls auth logout and redirects to /login; optional POST /api/v1/auth/logout with refresh_token in frontend/src/contexts/AuthContext.tsx
- [x] T017 [US2] Wire all /usermanagement/* routes to render UserManagementShell with outlet for child route content (dashboard, tenants, users, etc.) in frontend/src/routes/

**Checkpoint**: Platform hub and User Management shell are complete and testable per role.

---

## Phase 5: User Story 3 - User Management Dashboard (Priority: P2)

**Goal**: Dashboard at /usermanagement/dashboard showing current user name and effective permission keys from GET /api/v1/users/me.

**Independent Test**: Log in as System Admin or Tenant Admin, open User Management, confirm dashboard shows name and permission list from backend.

### Implementation for User Story 3

- [x] T018 [US3] Implement User Management dashboard page at frontend/src/pages/usermanagement/DashboardPage.tsx: display current user name and list of effective permission keys from auth context (sourced from GET /api/v1/users/me); layout per Figma Make and design system; role-specific variations if needed per spec

**Checkpoint**: User Story 3 complete; dashboard independently testable.

---

## Phase 6: User Story 4 - Tenant, User, User Group, Role, and Permission Screens (Priority: P1)

**Goal**: List (pagination, search, isActive), create, edit, detail, and status for Tenants, Users, User Groups, Roles; read-only Permissions for System Admin; all via generated client; updatedAt (or null) on update/status per contract-updates.md; structured error display.

**Independent Test**: Per entity: list, create, edit, change status using real backend; verify 409/400/403 show errorCode and message; Permissions screen only for System Admin.

### Implementation for User Story 4

- [x] T019 [P] [US4] Add shared ErrorBanner or toast component in frontend/src/components/shared/ErrorBanner.tsx to display API error body (errorCode, message) for 400, 403, 409; use in forms and list screens
- [x] T020 [US4] Implement Tenants list at frontend/src/pages/usermanagement/tenants/TenantListPage.tsx: GET /api/v1/tenants with pagination (pageNumber, pageSize), search, isActive filter via generated client; table with columns per specs/007-user-management-api/contracts/tenants-api.md; Tenant Admin sees only their tenant; System Admin may use selected tenant from shell to scope
- [x] T021 [US4] Implement Tenant create/edit/detail and status in frontend/src/pages/usermanagement/tenants/: create form (POST), edit form and detail (GET + PUT), status (PATCH .../status); request bodies include updatedAt from last GET or null per specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md; use drawers or forms per Figma; show structured errors on 409/400
- [ ] T022 [US4] Implement Users list at frontend/src/pages/usermanagement/users/UserListPage.tsx: GET /api/v1/users with pagination, search, isActive, optional tenantId (System Admin); columns per specs/007-user-management-api/contracts/users-api.md
- [ ] T023 [US4] Implement User create/edit/detail and status in frontend/src/pages/usermanagement/users/: POST create (firstName, lastName, email, password, tenantId, groupIds); GET detail; PUT update (groupIds, updatedAt; email immutable); PATCH status; updatedAt or null per contract-updates.md; 409 for duplicate email; use generated client and contracts
- [ ] T024 [US4] Implement User Groups list at frontend/src/pages/usermanagement/groups/UserGroupListPage.tsx: GET /api/v1/user-groups with pagination, search, isActive per specs/007-user-management-api/contracts/user-groups-api.md
- [ ] T025 [US4] Implement User Group create/edit/detail and status in frontend/src/pages/usermanagement/groups/: POST, GET, PUT, PATCH status; updatedAt or null per contract-updates.md; drawers or forms per Figma
- [ ] T026 [US4] Implement Roles list at frontend/src/pages/usermanagement/roles/RoleListPage.tsx: GET /api/v1/roles with pagination, search, isActive per specs/007-user-management-api/contracts/roles-api.md
- [ ] T027 [US4] Implement Role create/edit/detail and status in frontend/src/pages/usermanagement/roles/: POST, GET, PUT (permissionIds deduplicated, updatedAt or null), PATCH status; active groups check per contract; use contract-updates.md for updatedAt
- [ ] T028 [US4] Implement Permissions screen at frontend/src/pages/usermanagement/permissions/PermissionsPage.tsx: GET /api/v1/permissions read-only; route and nav visible only to System Admin; 403 for others show forbidden state per spec FR-016
- [ ] T029 [US4] Ensure all entity create/edit/status flows send request bodies per specs/007-user-management-api/contracts/ and apply updatedAt rule (value from last GET or null) from specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md; display 409 conflict message for optimistic locking failures

**Checkpoint**: User Story 4 complete; all entity screens wired to 007 APIs with correct contract and updatedAt handling.

---

## Phase 7: User Story 5 - Audit Logs (Priority: P2)

**Goal**: Audit Logs list with pagination and filters; Tenant Admin tenant-scoped; System Admin all or filter by tenantId; ActionType as returned by API.

**Independent Test**: Perform create/update actions then open Audit Logs; verify filters and tenant scoping; ActionType values match API (e.g. TENANT_CREATE, USER_ACTIVATE).

### Implementation for User Story 5

- [ ] T030 [US5] Implement Audit Logs page at frontend/src/pages/usermanagement/audit/AuditLogsPage.tsx: GET /api/v1/audit-logs with pageNumber, pageSize, optional filters (entityName, entityId, actionType, changedBy, startDate, endDate, tenantId for System Admin) per specs/007-user-management-api/contracts/audit-logs-api.md; Tenant Admin sees only their tenant; display ActionType as returned by API (no remapping)

**Checkpoint**: User Story 5 complete; audit list independently testable.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Error handling, remove mocks, E2E tests.

- [x] T031 Ensure all API error responses (400, 403, 409) display structured errorCode and message in UI across login and all entity screens (ErrorBanner or toast); generic 401 on login only
- [x] T032 Remove any mock data: delete or strip mockData.ts, MOCK_USER_DB in AuthContext, and any mock entity lists; ensure all data comes from generated client and 006/007 APIs per spec FR-019
- [x] T033 [P] Add Playwright E2E tests in frontend/tests/: login with valid credentials and assert redirect to /platform; login as Standard User and assert User Management card is not visible; login as System Admin or Tenant Admin and assert User Management card visible and navigation to /usermanagement/dashboard; at least one CRUD flow (e.g. tenant list and create); run against running backend per constitution Principle IX
- [x] T034 Validate quickstart: run backend and frontend per specs/008-frontend-usermanagement/quickstart.md; confirm login → platform → User Management → entity screens and Sign Out

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 (client and folders). **Blocks all user stories.**
- **Phase 3 (US1)**: Depends on Phase 2. Delivers login and redirect to platform (platform page may be minimal until US2).
- **Phase 4 (US2)**: Depends on Phase 2. Builds platform hub and User Management shell; can overlap with US1 if routes/guards done.
- **Phase 5 (US3)**: Depends on Phase 2 and US2 (shell). Dashboard inside User Management module.
- **Phase 6 (US4)**: Depends on Phase 2 and US2 (shell). Entity screens inside User Management module; can parallelize per entity (T020–T028 where different files).
- **Phase 7 (US5)**: Depends on Phase 2 and US2. Audit Logs screen.
- **Phase 8 (Polish)**: Depends on completion of desired user stories.

### User Story Dependencies

- **US1 (P1)**: After Foundational only. MVP = Setup + Foundational + US1 (login + redirect to platform).
- **US2 (P1)**: After Foundational; platform hub and shell.
- **US3 (P2)**: After US2 (need shell to show dashboard).
- **US4 (P1)**: After US2 (need shell and nav); entity tasks can run in parallel by entity.
- **US5 (P2)**: After US2.

### Parallel Opportunities

- T002, T003 (Setup) can run in parallel.
- T019 (ErrorBanner) can run early in US4 in parallel with T020–T028 (different files).
- T020–T028 (US4) different entities can be implemented in parallel by different developers (Tenants, Users, Groups, Roles, Permissions).
- T033 (E2E) can be written in parallel with T031–T032.

---

## Implementation Strategy

### MVP First (User Story 1 + minimal platform)

1. Complete Phase 1 (Setup) and Phase 2 (Foundational).
2. Complete Phase 3 (US1: login page, redirect to /platform).
3. Add minimal Phase 4 (US2): platform hub page with four cards (User Management card for admins, three Coming Soon) so redirect lands on a real page; optional minimal shell for User Management so "Manage" has a target.
4. **STOP and VALIDATE**: Login → platform hub; User Management card visibility by role.

### Incremental Delivery

1. Foundation (Phases 1–2) → then US1 (login + redirect).
2. US2 (platform hub + shell) → test platform and shell per role.
3. US3 (dashboard) → test dashboard.
4. US4 (entities) → add one entity at a time (e.g. Tenants first, then Users, Groups, Roles, Permissions).
5. US5 (Audit Logs) → then Polish (errors, remove mocks, E2E).

### Contract and Design References

- Use **specs/007-user-management-api/contracts/** for request/response shapes and error format.
- Apply **specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md** for every PUT and PATCH status (updatedAt from last GET or null).
- Use **Figma MCP** get_design_context and get_screenshot for [Figma Make design](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) when implementing each screen; align layout and Coming Soon treatment to design.

---

## Notes

- [P] = different files or no dependency on same-phase tasks.
- [USn] = task belongs to that user story for traceability.
- Each user story phase is independently testable once dependencies are done.
- Commit after each task or logical group; run lint and type check per project standards.
