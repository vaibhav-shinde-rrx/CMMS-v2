# Contract Updates: Parent 007 Contracts

**Subspec**: updatedat-null-request-schemas  
**Target**: `specs/007-user-management-api/contracts/`  
**Date**: 2026-03-09

Apply the following edits to the parent feature contracts. This file is the single checklist for implementers.

---

## 1. Tenants API (`contracts/tenants-api.md`)

### PUT /api/v1/tenants/{tenantId} — Request body row

**Replace** the Request body cell that says:
`tenantName, description, primaryContactName, primaryContactEmail, primaryContactPhone, secondaryContact* (all optional on update), **updatedAt** (required, for optimistic lock). TenantCode must NOT be sent or changed.`

**With**:
`tenantName, description, primaryContactName, primaryContactEmail, primaryContactPhone, secondaryContact* (all optional on update), **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated). TenantCode must NOT be sent or changed.`

### PATCH /api/v1/tenants/{tenantId}/status — Request body row

**Replace** the Request body cell that says:
`isActive (boolean), updatedAt (required)`

**With**:
`isActive (boolean), **updatedAt** (required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null / entity never updated).`

---

## 2. Users API (`contracts/users-api.md`)

Apply the same pattern to **PUT** and **PATCH .../status** request-body tables:
- **updatedAt**: required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null (entity never updated).

---

## 3. User Groups API (`contracts/user-groups-api.md`)

Apply the same pattern to **PUT** and **PATCH .../status** request-body tables:
- **updatedAt**: required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null (entity never updated).

---

## 4. Roles API (`contracts/roles-api.md`)

### PUT /api/v1/roles/{roleId} — Request body row

- **updatedAt**: required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null (entity never updated).
- **permissionIds**: Add a note: "Duplicate permissionIds in the request are allowed and are deduplicated; the effective set is used for ROLE_MODULE_PERMISSIONS."

### PATCH /api/v1/roles/{roleId}/status — Request body row

- **updatedAt**: required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null (entity never updated).
- **Business rule**: Clarify that "active group_roles" / "active groups" means groups with **IsActive = true** (per LDM). Deactivation → 400 with details.activeGroupCount when the role is assigned to any such group.

---

## 5. Audit Logs API (`contracts/audit-logs-api.md`)

### GET /api/v1/audit-logs

- **Auth**: Replace "authorized administrative role (per FRD §5.6.5)" with: "Bearer JWT; permission **TENANT_VIEW** (same as tenant list). Tenant Admin: tenant-scoped; System Admin: may see all or filter by tenantId."
- **Query**: Add a row or note for **startDate** / **endDate**:
  - **startDate**: inclusive — records with `changedAt >= startDate` are included.
  - **endDate**: exclusive — records with `changedAt < endDate` are included. To include the full end day, use endDate = desired_end_day + 1 day.

---

## 6. Parent spec (`specs/007-user-management-api/spec.md`)

Add or extend an **API conventions** (or equivalent) subsection:

- All timestamps in request/response are **UTC**. Responses use **ISO 8601** (with **Z** recommended).
- Optimistic locking compares **UpdatedAt** in **normalized form** (UTC, microsecond precision).
- For role deactivate dependency check, **"active groups"** means groups with **IsActive = true** (per LDM).

---

## 7. Permissions API (`contracts/permissions-api.md`)

No change required for updatedAt (permissions are read-only). If the contract does not already state the 403 body for non–System Admin, add:
- **403**: errorCode PERMISSION_DENIED (or as implemented); message e.g. "Only System Administrators can access the permission catalog."
