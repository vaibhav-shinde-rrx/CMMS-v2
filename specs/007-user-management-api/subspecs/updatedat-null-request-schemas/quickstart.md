# Quickstart: updatedAt Null & Concurrency Remediation

**Subspec**: updatedat-null-request-schemas  
**Parent**: 007-user-management-api  
**Date**: 2026-03-09

## Prerequisites

- Parent 007-user-management-api is implemented and runnable (backend, DB, migrations, seed).
- Phase 3 auth (JWT, get_current_user, require_permission) in place.
- Backend root: `backend/`. Specs: `specs/007-user-management-api/`.

## Remediation steps (summary)

1. **Request schemas**  
   In `backend/app/schemas/`: set `updatedAt` to `Optional[datetime] = None` (and docstring "value from GET or null if never updated") in:
   - `tenant.py`: TenantUpdate, TenantStatusUpdate  
   - `user_mgmt.py`: UserUpdate, UserStatusUpdate  
   - `user_group.py`: UserGroupUpdate, UserGroupStatusUpdate  
   - `role.py`: RoleUpdate, RoleStatusUpdate (ensure default None)

2. **Concurrency helper**  
   Add `backend/app/utils/` module (e.g. `concurrency.py` or `datetime_compare.py`) with a function that compares two `datetime | None` for optimistic lock: both None → match; one None → mismatch; else normalize both to UTC and microsecond and compare. Use this in tenant, user, user_group, and role services wherever concurrency is checked.

3. **Contract and spec updates**  
   Apply [contract-updates.md](./contract-updates.md) to `specs/007-user-management-api/contracts/` and add API conventions to parent [spec.md](../../spec.md) (timestamps UTC, ISO 8601 with Z, optimistic lock normalized, "active groups" = IsActive = true).

4. **MANUAL_TEST_GUIDE.md**  
   In `specs/007-user-management-api/MANUAL_TEST_GUIDE.md`: add full Permissions API subsection; add full Audit Logs API section (Tenant vs System Admin); for every update/status section add updatedAt (ISO or JSON null, not string "null") and "after successful update use returned updatedAt or new GET"; add "Token expired?" note; document Role Status 400 and "active groups" = IsActive = true.

5. **Optional tests**  
   Add or extend pytest for update/status (null, normalized match, mismatch → 409), GET /permissions (200 System Admin, 403 non–System Admin), GET /audit-logs (tenant-scoped vs cross-tenant).

## Verification

- Start backend; run Login; GET a tenant/user/group/role that has never been updated (UpdatedAt null). Send PUT or PATCH with `"updatedAt": null` → expect 200 (or 409 only if real conflict).
- GET entity → copy `updatedAt` → PUT or PATCH with that value (no other update) → expect 200.
- Run through [MANUAL_TEST_GUIDE.md](../../MANUAL_TEST_GUIDE.md) for tenants, users, user-groups, roles, permissions, and audit-logs; confirm status codes and response shapes per contracts.

## References

- [spec.md](./spec.md) — subspec requirements  
- [plan.md](./plan.md) — execution order and structure  
- [contract-updates.md](./contract-updates.md) — exact contract wording  
- [PROBLEMS-AND-AMBIGUITIES.md](../../PROBLEMS-AND-AMBIGUITIES.md) — source of issues
