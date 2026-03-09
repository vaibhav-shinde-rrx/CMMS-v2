# Subspec: updatedAt Null, Concurrency, Contracts & Manual Test Guide

**Parent feature**: 007-user-management-api  
**Subspec directory**: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas`  
**Created**: 2026-03-09  
**Status**: Draft  
**Input**: Remediate 007 so all endpoints behave per spec and FRD/LDM: request schemas accept updatedAt from GET or null when entity never updated; concurrency comparison normalized; contracts and manual test guide complete. No FRD/LDM changes.

**References**: [Parent spec](../../spec.md), [PROBLEMS-AND-AMBIGUITIES.md](../../PROBLEMS-AND-AMBIGUITIES.md), [REMEDIATION-PLAN.md](../../REMEDIATION-PLAN.md), FRD §5.1–5.6, [Logical_Data_Model.md](../../../../ref_docs/Logical_Data_Model.md).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Frontend can send updatedAt from GET or null (Priority: P1)

Frontend developers call PUT or PATCH update/status with the current row's UpdatedAt from the last GET, or with null when the entity has never been updated (GET returned null). The API must accept null and must not return 422 for valid null. After a successful update, the next request must use the updatedAt returned by that response or a fresh GET.

**Why this priority**: Without this, clients cannot perform the first update on never-updated entities and get incorrect validation errors.

**Independent Test**: GET entity that has UpdatedAt null; send PUT or PATCH with `"updatedAt": null`; expect 200 (or 409 only when a real concurrency conflict exists). Send string `"null"` or invalid datetime; expect validation error.

**Acceptance Scenarios**:

1. **Given** an entity that has never been updated (UpdatedAt is NULL in the data store), **When** the client sends PUT or PATCH with `updatedAt` set to JSON null, **Then** the request is accepted (no 422) and the operation succeeds or returns 409 only when there is a real concurrency condition.
2. **Given** the client sends `updatedAt` as the exact value returned by the last GET (or last successful update response), **When** no other update has occurred in between, **Then** the request succeeds (200) and does not return 409 due to serialization or precision differences.
3. **Given** the client sends `updatedAt` as a valid ISO 8601 datetime or JSON null, **When** the value matches the current row semantics (or null for never-updated), **Then** no 422 is returned; if the client sends the string `"null"` or placeholder text, **Then** the system returns a validation error.

---

### User Story 2 - Manual testers have full guide for all APIs (Priority: P2)

Manual testers follow a single guide that covers tenants, users, user-groups, roles, permissions, and audit-logs with full request/response details, query parameters, expected status codes, and access rules. For update/status sections, the guide states that updatedAt must be a valid ISO 8601 datetime or JSON null (not the string "null"); after any successful update, the next request must use the updatedAt from that response or a new GET. A short note explains token expiry (re-login and replace token on AUTH_TOKEN_INVALID). For Role Status, 400 with ROLE_DEACTIVATE_DEPENDENCIES and details.activeGroupCount when the role is assigned to active groups is documented; "active groups" means groups with IsActive = true.

**Why this priority**: Ensures consistent, repeatable manual verification and reduces support confusion.

**Independent Test**: Execute the guide end-to-end for each API area; verify status codes and response shapes per contracts; verify 403 for Permissions when not System Admin; verify tenant-scoped vs cross-tenant for Audit Logs.

**Acceptance Scenarios**:

1. **Given** a dedicated subsection for GET /api/v1/permissions, **When** the tester follows it with a System Admin token, **Then** they receive 200 with the documented response shape (items, totalCount, pageNumber, pageSize, totalPages; item fields per permissions contract); with a non–System Admin token, **Then** they receive 403 with the documented error body.
2. **Given** a full section for GET /api/v1/audit-logs, **When** the tester uses a Tenant Admin token, **Then** they see only their tenant's logs; when using a System Admin token, **Then** they can see all or filter by tenantId; the section documents which permission gates the endpoint.
3. **Given** every update and status section (Tenant, User, User Group, Role), **When** the tester reads the guide, **Then** they see explicit instructions that updatedAt must be ISO 8601 or JSON null (not string "null"), and that after any successful PUT/PATCH they must use the returned updatedAt or perform a new GET for the next update.

---

### User Story 3 - Spec and contracts clearly define semantics (Priority: P2)

Reviewers and implementers see unambiguous definitions for updatedAt in request bodies, datetime format and normalization for optimistic locking, audit-logs filter semantics (startDate/endDate inclusive or exclusive), which permission gates GET audit-logs, whether duplicate permissionIds are allowed or rejected on role update, and that "active groups" for role deactivate means groups with IsActive = true.

**Why this priority**: Prevents drift between implementation, frontend, and documentation.

**Independent Test**: Read spec and contracts; confirm each of the above is stated; implement or test against these rules and verify consistent behaviour.

**Acceptance Scenarios**:

1. **Given** the contracts for tenants, users, user-groups, and roles, **When** reading the PUT and PATCH status request-body tables, **Then** they state explicitly: updatedAt is required in the request body; value must be the current row's UpdatedAt from the last GET, or null if GET returned null (entity never updated).
2. **Given** the spec or an API conventions subsection, **When** reading timestamp and locking rules, **Then** all timestamps are UTC; responses use ISO 8601 (Z recommended); optimistic locking compares UpdatedAt in normalized form (e.g. UTC, microsecond precision).
3. **Given** the audit-logs contract, **When** reading filter semantics, **Then** startDate/endDate are defined as inclusive or exclusive (e.g. inclusive start, exclusive end), and the permission(s) required for GET audit-logs are stated (e.g. TENANT_VIEW).

---

### Edge Cases

- Entity never updated (UpdatedAt NULL): client sends `updatedAt: null` → accepted; client omits field where implementation treats omit as null → behaviour documented in contract.
- Same logical instant from GET sent back: normalization (UTC, microsecond) must yield match → 200, not 409.
- One of entity.updated_at or body.updatedAt is None, the other is not → treat as mismatch → 409.
- Client sends string `"null"` or invalid literal for updatedAt → validation error (not 422 for "valid null").
- Duplicate permissionIds in role update request: contract must state whether allowed (deduplicated) or rejected with 400.
- Role deactivation when role is assigned to active groups (IsActive = true): 400 with ROLE_DEACTIVATE_DEPENDENCIES and details.activeGroupCount; "active groups" is defined per LDM.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: All update and status request schemas for tenants, users, user-groups, and roles MUST accept updatedAt as either a valid datetime or null (entity never updated). The client MUST be able to send the value from the last GET or null when GET returned null; the system MUST NOT return 422 for valid null.
- **FR-002**: Optimistic locking comparison MUST treat two values as equal when both are None; when one is None and the other is not, the system MUST treat as mismatch and return 409. Comparison MUST use a single defined normalization (e.g. UTC, microsecond precision) so that the same logical instant from GET does not yield a false 409.
- **FR-003**: In the contracts for tenants, users, user-groups, and roles, the PUT and PATCH status request-body tables MUST state explicitly: updatedAt is required in the request body; value must be the current row's UpdatedAt from the last GET, or null if GET returned null (entity never updated).
- **FR-004**: The spec or a short API conventions subsection MUST state: all timestamps in request/response are UTC; responses use ISO 8601 (with Z recommended); optimistic locking compares UpdatedAt in normalized form (UTC, microsecond).
- **FR-005**: The audit-logs contract MUST state whether startDate/endDate are inclusive or exclusive (e.g. inclusive start, exclusive end) and MUST document which permission(s) gate GET audit-logs (e.g. TENANT_VIEW).
- **FR-006**: The roles contract MUST state whether duplicate permissionIds in the request are allowed (and deduplicated) or rejected with 400.
- **FR-007**: The spec MUST state that "active groups" for the role deactivate dependency check means groups with IsActive = true (per LDM).
- **FR-008**: MANUAL_TEST_GUIDE.md MUST include a full subsection for GET /api/v1/permissions (method, URL, headers, query params, expected 200 response shape, expected 403 when caller is not System Admin with documented error body).
- **FR-009**: MANUAL_TEST_GUIDE.md MUST include a full section for GET /api/v1/audit-logs (method, URL, headers, query params, expected 200 response shape, Tenant Admin vs System Admin access rules, and which permission is required).
- **FR-010**: In MANUAL_TEST_GUIDE.md, for every update and status section (Tenant, User, User Group, Role), the guide MUST state that updatedAt must be a valid ISO 8601 datetime or JSON null (not the string "null" or placeholder). The guide MUST note that after any successful PUT or PATCH update, the next update or status change must use the updatedAt value returned by that response or a new GET. The guide MUST include a short "Token expired?" note: on AUTH_TOKEN_INVALID, re-run Login and replace the token, then retry. For Role Status, the guide MUST state that 400 with ROLE_DEACTIVATE_DEPENDENCIES and details.activeGroupCount when the role is assigned to active groups is expected, and that "active groups" means groups with IsActive = true.
- **FR-011**: (Optional) Automated tests MUST cover: update/status with updatedAt null when DB row has UpdatedAt NULL (200 or 409 only when concurrency applies); updatedAt equal to current row after normalization → 200; updatedAt different from current row → 409; GET /permissions 200 with System Admin token and 403 with non–System Admin token; GET /audit-logs tenant-scoped for Tenant Admin and cross-tenant or filtered for System Admin.

### Key Entities

- Same as parent 007: Tenant, User, User Group, Role, Module Permission, Audit Log. This subspec does not add entities; it aligns request/response semantics and documentation with LDM (UpdatedAt nullable on tenants, users, user_groups, roles).

## Assumptions

- Parent 007-user-management-api is implemented (tenants, users, user-groups, roles, permissions, audit-logs). Phase 3 (auth, JWT, get_current_user, require_permission) is done.
- No changes to FRD or Logical Data Model documents; spec and contracts clarify existing intent.
- Backend is Python 3.12+, FastAPI, Pydantic v2; request schemas live in backend/app/schemas/; services in backend/app/services/; contracts in specs/007-user-management-api/contracts/.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All update/status request schemas accept updatedAt null when the entity was never updated; no 422 for valid null on any of tenant, user, user-group, or role.
- **SC-002**: Concurrency check uses normalized datetime and None handling; when the client sends back the same logical instant from GET (no other update in between), the response is 200, not 409.
- **SC-003**: MANUAL_TEST_GUIDE.md includes full Permissions API subsection (request, params, 200 shape, 403 body) and full Audit Logs API section (request, params, 200 shape, Tenant Admin vs System Admin scenarios, permission required).
- **SC-004**: Guide explicitly states updatedAt format (ISO or JSON null, not string "null"), use of latest GET or last response after update, and token refresh on AUTH_TOKEN_INVALID; Role Status 400 with activeGroupCount is documented as expected when role is in active groups.
- **SC-005**: Spec and contracts explicitly allow null for updatedAt in request bodies and document datetime normalization, audit filter semantics and GET audit-logs permission, duplicate permissionIds behaviour, and "active groups" definition.
- **SC-006**: (Optional) Automated tests cover update/status with null and concurrency, permissions 200/403, and audit-logs scope.
- **SC-007**: A full manual run-through of MANUAL_TEST_GUIDE.md for tenants, users, user-groups, roles, permissions, and audit-logs completes with correct status codes and response shapes per FRD and LDM.
