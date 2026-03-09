# Implementation Plan: updatedAt Null, Concurrency, Contracts & Manual Test Guide

**Subspec**: updatedat-null-request-schemas  
**Parent feature**: 007-user-management-api  
**Date**: 2026-03-09  
**Spec**: [spec.md](./spec.md)  
**Input**: [spec.md](./spec.md), [PROBLEMS-AND-AMBIGUITIES.md](../../PROBLEMS-AND-AMBIGUITIES.md), [REMEDIATION-PLAN.md](../../REMEDIATION-PLAN.md)

## Summary

Remediate 007 so that: (1) all update/status request schemas accept updatedAt as datetime or null (per LDM nullable UpdatedAt); (2) concurrency comparison uses normalized datetime and correct None handling to avoid false 409s; (3) contracts and spec explicitly document updatedAt, datetime, audit filter, and permission semantics; (4) MANUAL_TEST_GUIDE.md has full sections for Permissions and Audit Logs and clear updatedAt/token guidance. No FRD/LDM changes. Implementation and documentation only.

## Technical Context

**Language/Version**: Python 3.12+ (backend)  
**Primary Dependencies**: FastAPI, Pydantic v2, SQLModel, SQLAlchemy 2.x (async)  
**Storage**: PostgreSQL 16+ (existing LDM; no schema change)  
**Testing**: pytest (backend); manual testing per MANUAL_TEST_GUIDE.md  
**Target Platform**: Backend API; specs/007 documentation  
**Project Type**: Web service (backend); documentation in specs tree  
**Performance Goals**: No new performance requirements; concurrency check remains O(1) comparison.  
**Constraints**: No changes to FRD or Logical Data Model; align to existing nullable UpdatedAt and UTC timestamps.  
**Scale/Scope**: Same as parent 007; remediation only.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|----------|--------|--------|
| **I. Layered separation** | Pass | Changes in schemas (DTO), services (concurrency logic), utils (normalization helper). No business logic in API layer. |
| **II. Backend / frontend** | Pass | Backend and specs only; no frontend code. |
| **III. Async-first** | Pass | No new I/O; datetime helper is pure. Services already async. |
| **IV. Type safety** | Pass | Pydantic schemas; type-annotated helper. |
| **V. Folder structure** | Pass | backend/app/schemas/, backend/app/services/, backend/app/utils/ per constitution. |
| **VI. No monoliths** | Pass | Shared helper in utils; no new circular deps. |
| **VII. Docker** | Pass | No Docker or compose changes. |
| **VIII. Security** | Pass | No auth/schema changes to security model. |
| **IX. Testing** | Pass | Optional pytest per spec; manual guide updates. Test layout mirrors app if tests added. |

No violations. Complexity Tracking table not required.

## Project Structure

### Documentation (this subspec)

```text
specs/007-user-management-api/subspecs/updatedat-null-request-schemas/
├── spec.md                # Subspec specification
├── plan.md                # This file
├── research.md            # Phase 0 output
├── data-model.md          # Phase 1 output (no new entities; references parent)
├── quickstart.md          # Phase 1 output
├── contract-updates.md    # Phase 1: exact wording for parent contract edits
├── tasks.md               # Phase 2 output (/speckit.tasks — not created by plan)
└── checklists/
    └── requirements.md    # Spec quality checklist
```

Parent feature (updated by this subspec):

```text
specs/007-user-management-api/
├── spec.md                # Clarifications only if needed (e.g. "active groups", API conventions)
├── MANUAL_TEST_GUIDE.md   # Update: Permissions, Audit Logs, updatedAt, token
└── contracts/             # Update: tenants, users, user-groups, roles, audit-logs, permissions
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── api/v1/            # No structural change; routes unchanged
│   ├── schemas/           # tenant.py, user_mgmt.py, user_group.py, role.py (updatedAt optional)
│   ├── services/          # tenant_service, user_service, user_group_service, role_service (concurrency)
│   └── utils/             # New: datetime normalization helper for optimistic lock comparison
└── tests/
    └── api/v1/            # Optional: test_tenants, test_users_mgmt, test_user_groups, test_roles, test_permissions, test_audit_logs
```

**Structure decision**: Subspec follows parent 007 backend layout. New artifact: single helper module under `backend/app/utils/`. Contract and guide updates live in parent `specs/007-user-management-api/`; this subspec holds plan, research, data-model, quickstart, and a contract-updates checklist for implementers.

## Phase 0: Research

See [research.md](./research.md). Decisions: datetime normalization (UTC, microsecond); helper signature and None handling; duplicate permissionIds (deduplicate); audit date filter semantics (inclusive start, exclusive end).

## Phase 1: Design & Contracts

- **data-model.md**: No new entities. Subspec aligns request semantics (updatedAt nullable) with existing LDM. See [data-model.md](./data-model.md).
- **Contract updates**: Parent contracts in `../../contracts/` are updated per [contract-updates.md](./contract-updates.md) (exact table rows and wording).
- **quickstart.md**: Prerequisites (parent 007 running), remediation steps, verification via MANUAL_TEST_GUIDE.md. See [quickstart.md](./quickstart.md).

## Execution Order

1. **Request schemas** — Change update/status schemas so updatedAt is `Optional[datetime] = None`. Files: `backend/app/schemas/tenant.py`, `user_mgmt.py`, `user_group.py`, `role.py`. Docstrings: "value from GET or null if never updated."
2. **Concurrency helper** — Add shared helper in `backend/app/utils/` to normalize two datetimes for equality (UTC, microsecond) and handle None (both None → match; one None → mismatch). Use in tenant, user, user_group, role services wherever concurrency is checked.
3. **Contract clarifications** — Apply [contract-updates.md](./contract-updates.md) to parent `specs/007-user-management-api/contracts/`. Add API conventions to parent spec if not already present (timestamps UTC, ISO 8601 with Z, optimistic lock normalized; "active groups" = IsActive = true).
4. **MANUAL_TEST_GUIDE.md** — Add/expand: Permissions API (full subsection); Audit Logs API (full section); updatedAt and token notes for every update/status section; Role Status 400 and "active groups" definition.
5. **Optional automated tests** — pytest: update/status with updatedAt null, normalized equality, mismatch → 409; GET /permissions 200/403; GET /audit-logs scope.

## Dependencies

- 007-user-management-api implemented (all routers, services, repos).
- Phase 3 auth (JWT, get_current_user, require_permission) in place.
- PROBLEMS-AND-AMBIGUITIES.md and REMEDIATION-PLAN.md as input.

## Verification

- All update/status endpoints accept `updatedAt: null` when entity never updated (no 422).
- GET → copy updatedAt → PUT/PATCH (no other update) → 200.
- Full run-through of MANUAL_TEST_GUIDE.md for tenants, users, user-groups, roles, permissions, audit-logs passes per contracts and FRD.
