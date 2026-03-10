# Tasks: updatedAt Null, Concurrency, Contracts & Manual Test Guide

**Subspec**: updatedat-null-request-schemas  
**Parent feature**: 007-user-management-api  
**Input**: Design documents from `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/`  
**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contract-updates.md](./contract-updates.md), [MANUAL_TEST_GUIDE.md](../../MANUAL_TEST_GUIDE.md)

**Organization**: Tasks are grouped by user story. Backend changes use `backend/app/`; tests use `backend/tests/` mirroring app structure per constitution. Documentation updates in parent `specs/007-user-management-api/`.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story (US1, US2, US3) for traceability
- All tasks include exact file paths

## Path Conventions

- **Backend**: `backend/app/schemas/`, `backend/app/services/`, `backend/app/utils/`
- **Tests**: `backend/tests/api/v1/` (mirror `backend/app/api/v1/` per constitution IX)
- **Docs**: `specs/007-user-management-api/` (contracts/, MANUAL_TEST_GUIDE.md, spec.md)

---

## Phase 1: Setup

**Purpose**: Verify parent 007 and subspec context before remediation.

- [x] T001 Verify parent 007 backend structure and subspec docs: `backend/app/schemas/tenant.py`, `user_mgmt.py`, `user_group.py`, `role.py` exist; `backend/app/services/` and `backend/app/utils/` exist; subspec [plan.md](./plan.md), [contract-updates.md](./contract-updates.md), [research.md](./research.md) are present

---

## Phase 2: Foundational (Blocking)

**Purpose**: Shared concurrency helper required by all update/status services.

**⚠️ CRITICAL**: No user story implementation can begin until this phase is complete.

- [x] T002 Add shared datetime comparison helper in `backend/app/utils/`: function that accepts two `datetime | None`, returns True if both None, False if one None and other not, else equality after normalizing both to UTC and microsecond precision; use in tenant, user, user_group, and role services for optimistic lock check (see [research.md](./research.md))

**Checkpoint**: Helper ready — US1 schema and service tasks can proceed.

---

## Phase 3: User Story 1 — Frontend can send updatedAt from GET or null (Priority: P1)

**Goal**: All update/status request schemas accept updatedAt as datetime or null; concurrency comparison uses normalized datetime and None handling so clients do not get 422 for valid null or false 409 when sending back the same instant from GET.

**Independent Test**: GET entity with UpdatedAt null; PUT or PATCH with `"updatedAt": null` → 200 (or 409 only when real conflict). GET entity, copy updatedAt, PUT/PATCH with that value (no other update) → 200.

### Implementation for User Story 1

- [x] T003 [P] [US1] Change TenantUpdate and TenantStatusUpdate in `backend/app/schemas/tenant.py` so updatedAt is Optional[datetime] = None with docstring "value from GET or null if never updated"
- [x] T004 [P] [US1] Change UserUpdate and UserStatusUpdate in `backend/app/schemas/user_mgmt.py` so updatedAt is Optional[datetime] = None with docstring "value from GET or null if never updated"
- [x] T005 [P] [US1] Change UserGroupUpdate and UserGroupStatusUpdate in `backend/app/schemas/user_group.py` so updatedAt is Optional[datetime] = None (ensure default None) with docstring "value from GET or null if never updated"
- [x] T006 [P] [US1] Ensure RoleUpdate and RoleStatusUpdate in `backend/app/schemas/role.py` use Optional[datetime] = None with default None and docstring "value from GET or null if never updated"
- [x] T007 [US1] Use shared concurrency helper in tenant update and status in `backend/app/services/tenant_service.py`: replace raw comparison with helper; both None → match; one None → 409
- [x] T008 [US1] Use shared concurrency helper in user update and status in `backend/app/services/user_service.py`: replace raw comparison with helper; both None → match; one None → 409
- [x] T009 [US1] Use shared concurrency helper in user group update and status in `backend/app/services/user_group_service.py`: replace raw comparison with helper; both None → match; one None → 409
- [x] T010 [US1] Use shared concurrency helper in role update and status in `backend/app/services/role_service.py`: replace raw comparison with helper; both None → match; one None → 409

**Checkpoint**: User Story 1 complete; update/status accept null and concurrency is normalized.

---

## Phase 4: User Story 2 — Manual testers have full guide (Priority: P2)

**Goal**: MANUAL_TEST_GUIDE.md includes full Permissions and Audit Logs sections and explicit updatedAt/token guidance for every update/status section.

**Independent Test**: Follow guide for permissions (200 System Admin, 403 non–System Admin), audit-logs (Tenant Admin tenant-scoped, System Admin all/filtered), and update/status sections (updatedAt format and token note).

### Implementation for User Story 2

- [x] T011 [US2] Add or expand dedicated subsection for GET /api/v1/permissions in `specs/007-user-management-api/MANUAL_TEST_GUIDE.md`: method GET, URL {{BASE_URL}}/api/v1/permissions, headers Authorization Bearer {{TOKEN}}, query pageNumber, pageSize (max 100), optional search, isActive; expected 200 response shape (items with modulePermissionId, moduleName, permissionName, permissionKey, description, isActive, createdAt, updatedAt, createdBy, updatedBy; totalCount, pageNumber, pageSize, totalPages); expected 403 when caller is not System Admin (errorCode PERMISSION_DENIED, message e.g. "Only System Administrators can access the permission catalog.")
- [x] T012 [US2] Expand "Test Audit Logs API" into full section in `specs/007-user-management-api/MANUAL_TEST_GUIDE.md`: method GET, URL {{BASE_URL}}/api/v1/audit-logs, headers Authorization Bearer {{TOKEN}}, query pageNumber, pageSize (max 100), optional entityName, entityId, actionType, changedBy, startDate, endDate, tenantId (System Admin only); expected 200 response shape (items with auditId, entityName, entityId, actionType, oldValue, newValue, changedAt, changedBy, tenantId; totalCount, pageNumber, pageSize, totalPages); access rules: Tenant Admin sees only their tenant's logs, System Admin sees all or filter by tenantId; document which permission gates GET audit-logs (e.g. TENANT_VIEW)
- [x] T013 [US2] In `specs/007-user-management-api/MANUAL_TEST_GUIDE.md`, for every update and status section (Tenant, User, User Group, Role): state that updatedAt must be valid ISO 8601 datetime or JSON null (not the string "null" or placeholder); add note that after any successful PUT or PATCH update, the next update or status change must use the updatedAt value returned by that response or perform a new GET; add short "Token expired?" note (if AUTH_TOKEN_INVALID, re-run Login and replace {{TOKEN}}, then retry); for Role Status, state that 400 with ROLE_DEACTIVATE_DEPENDENCIES and details.activeGroupCount when the role is assigned to active groups is expected, and "active groups" means groups with IsActive = true (per LDM)

**Checkpoint**: User Story 2 complete; manual guide covers all APIs with full request/response and updatedAt/token clarity.

---

## Phase 5: User Story 3 — Spec and contracts clearly define semantics (Priority: P2)

**Goal**: Contracts and parent spec explicitly state updatedAt (value from GET or null), datetime normalization, audit filter semantics, GET audit-logs permission, duplicate permissionIds behaviour, and "active groups" definition.

**Independent Test**: Read contracts and spec; confirm each clarification is present; implement or test against these rules.

### Implementation for User Story 3

- [x] T014 [US3] Apply [contract-updates.md](./contract-updates.md) to parent contracts: update PUT and PATCH status request-body rows in `specs/007-user-management-api/contracts/tenants-api.md`, `users-api.md`, `user-groups-api.md`, `roles-api.md` with updatedAt wording (required in body; value from GET or null if never updated); add permissionIds duplicate note and "active groups" clarification in roles-api.md; update `specs/007-user-management-api/contracts/audit-logs-api.md` with startDate/endDate inclusive/exclusive and permission (e.g. TENANT_VIEW) for GET audit-logs; add 403 body for permissions in `specs/007-user-management-api/contracts/permissions-api.md` if missing
- [x] T015 [US3] Add or extend API conventions in `specs/007-user-management-api/spec.md`: all timestamps in request/response are UTC; responses use ISO 8601 (with Z recommended); optimistic locking compares UpdatedAt in normalized form (UTC, microsecond precision); "active groups" for role deactivate dependency check means groups with IsActive = true (per LDM)

**Checkpoint**: User Story 3 complete; spec and contracts are unambiguous for implementers and testers.

---

## Phase 6: Automated Tests (per MANUAL_TEST_GUIDE and constitution)

**Purpose**: Add or extend pytest for all 007 APIs per [MANUAL_TEST_GUIDE.md](../../MANUAL_TEST_GUIDE.md) and constitution IX (backend tests mirror app structure, pytest, async patterns, isolated fixtures). Cover remediation behaviour (updatedAt null, concurrency) and API access (permissions 200/403, audit-logs scope).

**Independent Test**: Run `pytest backend/tests/api/v1/`; all new/updated tests pass; coverage maintained.

### Tests for update/status (updatedAt null and concurrency)

- [x] T016 [P] Add or extend tests in `backend/tests/api/v1/test_tenants.py`: PUT/PATCH status with body updatedAt null when DB row UpdatedAt is NULL → 200 (or 409 only when concurrency applies); PUT/PATCH with updatedAt equal to current row after normalization → 200; PUT/PATCH with updatedAt different from current row → 409
- [x] T017 [P] Add or extend tests in `backend/tests/api/v1/test_users_mgmt.py`: same as T016 for user update and status (updatedAt null → 200, normalized match → 200, mismatch → 409)
- [x] T018 [P] Add or extend tests in `backend/tests/api/v1/test_user_groups.py`: same as T016 for user group update and status (updatedAt null → 200, normalized match → 200, mismatch → 409)
- [x] T019 [P] Add or extend tests in `backend/tests/api/v1/test_roles.py`: same as T016 for role update and status (updatedAt null → 200, normalized match → 200, mismatch → 409)

### Tests for Permissions and Audit Logs APIs

- [x] T020 [P] Add or extend tests in `backend/tests/api/v1/test_permissions.py`: GET /api/v1/permissions returns 200 with System Admin token (response shape: items, totalCount, pageNumber, pageSize, totalPages); GET /api/v1/permissions returns 403 with non–System Admin token (errorCode PERMISSION_DENIED or equivalent)
- [x] T021 [P] Add or extend tests in `backend/tests/api/v1/test_audit_logs.py`: GET /api/v1/audit-logs with Tenant Admin token returns only that tenant's logs; GET /api/v1/audit-logs with System Admin token returns all or filter by tenantId; pagination and response shape (items, totalCount, pageNumber, pageSize, totalPages) per contract

**Checkpoint**: Automated tests cover tenants, users, user-groups, roles, permissions, and audit-logs per MANUAL_TEST_GUIDE and constitution; update/status null and concurrency behaviour verified.

---

## Phase 7: Polish & Verification

**Purpose**: Final validation and documentation.

- [x] T022 Run verification per [quickstart.md](./quickstart.md): start backend; run Login; GET entity with UpdatedAt null, send PUT or PATCH with "updatedAt": null → expect 200 or 409 only when real conflict; GET entity, copy updatedAt, PUT/PATCH with that value → expect 200; run through MANUAL_TEST_GUIDE.md for tenants, users, user-groups, roles, permissions, and audit-logs and confirm status codes and response shapes per contracts and FRD

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 — BLOCKS US1 implementation.
- **Phase 3 (US1)**: Depends on Phase 2. Schema tasks T003–T006 can run in parallel; service tasks T007–T010 after helper and schemas.
- **Phase 4 (US2)**: Can run after Phase 1 (docs only); can overlap with Phase 3.
- **Phase 5 (US3)**: Can run after Phase 1 (docs only); can overlap with Phase 3–4.
- **Phase 6 (Automated tests)**: Depends on Phase 3 complete (implementation under test). T016–T021 can run in parallel.
- **Phase 7 (Polish)**: Depends on Phases 3–6 complete.

### User Story Dependencies

- **US1 (P1)**: After Phase 2 only — schemas and services.
- **US2 (P2)**: No code dependency — MANUAL_TEST_GUIDE updates.
- **US3 (P2)**: No code dependency — contract and spec updates.

### Parallel Opportunities

- T003, T004, T005, T006 (schemas) can run in parallel.
- T016–T021 (all test files) can run in parallel after US1 is complete.
- US2 and US3 (docs/contracts) can be done in parallel with each other and with US1 if different owners.

---

## Implementation Strategy

### MVP First (User Story 1)

1. Complete Phase 1 (Setup).
2. Complete Phase 2 (Foundational — concurrency helper).
3. Complete Phase 3 (US1 — schemas + services).
4. **STOP and VALIDATE**: PUT/PATCH with updatedAt null and with copied GET value; no 422 for null, no false 409.
5. Proceed to Phase 4–5 (docs) and Phase 6 (tests).

### Incremental Delivery

1. Phase 1 + 2 → helper ready.
2. Phase 3 (US1) → update/status behaviour correct.
3. Phase 4 (US2) → manual guide complete.
4. Phase 5 (US3) → contracts and spec clear.
5. Phase 6 → automated tests for all APIs per MANUAL_TEST_GUIDE and constitution.
6. Phase 7 → full verification.

---

## Notes

- [P] = different files, no dependency on same-phase incomplete tasks.
- [USn] = task belongs to User Story n for traceability.
- Backend tests must mirror `backend/app/` under `backend/tests/` per constitution IX; use pytest and async patterns for async code.
- MANUAL_TEST_GUIDE and contracts live in parent `specs/007-user-management-api/`; subspec [contract-updates.md](./contract-updates.md) is the checklist for T014.
