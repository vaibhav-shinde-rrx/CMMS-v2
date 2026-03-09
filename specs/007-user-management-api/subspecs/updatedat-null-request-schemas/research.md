# Research: updatedAt Null, Concurrency, Contracts & Manual Test Guide

**Subspec**: updatedat-null-request-schemas  
**Date**: 2026-03-09  
**Input**: [spec.md](./spec.md), [PROBLEMS-AND-AMBIGUITIES.md](../../PROBLEMS-AND-AMBIGUITIES.md)

## 1. Datetime normalization for optimistic locking

**Decision**: Normalize both values to UTC with microsecond precision before equality comparison. Use a single shared helper so tenant, user, user_group, and role services behave identically.

**Rationale**: GET may serialize `updatedAt` with different precision or timezone (naive vs aware) than the DB or Pydantic; raw comparison can yield false 409s. LDM and spec state UTC; Python `datetime` supports microseconds. Truncating to microseconds (or storing in DB with microsecond precision) avoids nanosecond-level mismatches.

**Alternatives considered**:
- Exact byte/string comparison: rejected because serialization format can differ (e.g. trailing Z, fractional seconds).
- Millisecond precision: acceptable but LDM/spec do not require it; microsecond is the common Python/PostgreSQL default and avoids extra rounding.

**Implementation note**: Helper signature: accept two values (datetime | None); return True if both None, False if one None and other not, else compare after converting to UTC and truncating to microseconds (e.g. `replace(tzinfo=timezone.utc)` if naive, then truncate).

---

## 2. Duplicate permissionIds on role update

**Decision**: Allow duplicate permissionIds in the request and treat as a set (deduplicate). Do not return 400 for duplicates.

**Rationale**: Client-friendly (e.g. merging lists from UI); spec requires "at least one permission" and does not require uniqueness. Deduplication is deterministic and avoids client-side pre-validation. Rejecting with 400 would force every client to deduplicate before sending.

**Alternatives considered**:
- Reject 400: would require contract and validation; more strict but less flexible. Rejected in favor of deduplication for consistency with "at least one" and simpler clients.

**Contract**: State in roles contract: "Duplicate permissionIds in the request are allowed and are deduplicated; the effective set is used for ROLE_MODULE_PERMISSIONS."

---

## 3. Audit log filter: startDate / endDate semantics

**Decision**: Document as **inclusive start**, **exclusive end** (half-open interval [startDate, endDate)).

**Rationale**: Common for time ranges (avoids double-counting the end instant); aligns with many query APIs (e.g. `changedAt >= startDate AND changedAt < endDate`). If the contract currently implies something else, this research fixes the documented behaviour.

**Contract**: In audit-logs contract, state: "startDate: inclusive (records with changedAt >= startDate are included). endDate: exclusive (records with changedAt < endDate are included). Use endDate = desired_end + 1 day if you want 'through end of day'."

---

## 4. Permission gating GET audit-logs

**Decision**: Document that GET /api/v1/audit-logs is gated by **TENANT_VIEW** (or the same permission used in the current implementation). No change to implementation unless current code differs; document the actual permission in the contract.

**Rationale**: PROBLEMS-AND-AMBIGUITIES notes that audit_logs route uses `require_permission("TENANT_VIEW")`. FRD §5.6.5 describes authorized administrative role; documenting the concrete permission key (e.g. TENANT_VIEW) ensures manual testers and frontend use a token with that scope.

**Implementation note**: Verify in `backend/app/api/v1/audit_logs.py` which permission is required and record it in contract-updates.md and the audit-logs contract.

---

## 5. Helper module location and naming

**Decision**: Add a single module under `backend/app/utils/` (e.g. `datetime_compare.py` or `concurrency.py`) with a function such as `updated_at_matches(entity_updated_at: datetime | None, body_updated_at: datetime | None) -> bool`.

**Rationale**: Constitution V places pure utilities in `backend/app/utils/`. One module keeps concurrency semantics in one place and avoids scattering comparison logic across four services.

**Alternatives considered**:
- Inline in each service: rejected to avoid duplication and drift.
- In schemas: rejected; comparison is not a schema concern.
