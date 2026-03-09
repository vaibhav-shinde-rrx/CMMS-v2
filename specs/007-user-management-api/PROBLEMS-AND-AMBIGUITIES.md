# 007 User Management API — Problems and Ambiguities

**Feature**: 007-user-management-api  
**Purpose**: Single reference of all API problems observed during manual testing and all ambiguities (current or that may arise after changes). No code changes in this document; spec remains source of truth.  
**References**: [spec.md](./spec.md), [MANUAL_TEST_GUIDE.md](./MANUAL_TEST_GUIDE.md), FRD, [Logical_Data_Model.md](../../ref_docs/Logical_Data_Model.md), contracts in `contracts/`.

---

## 1. Problem List (from manual testing and code analysis)

### 1.1 Schema: `updatedAt` does not accept `null` (validation errors)

**Observed**

- **Update Tenant** (PUT `/api/v1/tenants/{tenantId}`): Body `{ "tenantName": "...", "updatedAt": null }` → `422` with `"type": "datetime_type"`, `"msg": "Input should be a valid datetime"`. GET tenant can return `updatedAt: null` when the row was never updated; the guide instructs sending `null` or omitting in that case.
- **Tenant Status** (PATCH `/api/v1/tenants/{tenantId}/status`): Body `{ "isActive": false, "updatedAt": null }` → same datetime validation error. Sending string `"value"` or `"null"` → `"input is too short"` / invalid datetime.
- **Update User** (PUT `/api/v1/users/{userId}`): Body with `"updatedAt": null` → `datetime_type` validation error.
- **User Status** (PATCH `/api/v1/users/{userId}/status`): Body `{ "isActive": false, "updatedAt": null }` → same.
- **User Group Status** (PATCH `/api/v1/user-groups/{groupId}/status`): Body with `updatedAt: null` → same class of error (schema uses required `datetime`).
- **Update Role** (PUT) and **Role Status** (PATCH): Schemas use `Optional[datetime] = Field(...)`; if `Field(...)` is interpreted as required presence, sending `null` may still be valid for Optional type, but behaviour was inconsistent in testing (see also token/scope issues below).

**Root cause (code)**

- In **tenant**, **user**, and **user group status** schemas, `updatedAt` is declared as `datetime = Field(...)` (required, non-optional). LDM and spec allow “value from GET or **null if never updated**”; GET responses correctly return `updatedAt: null` when the DB column is NULL. The request schemas do not allow `null`, so the client cannot satisfy the spec when the entity was never updated.
- **UserGroupUpdate** uses `updatedAt: Optional[datetime] = Field(...)`; the type allows `None`, so sending `"updatedAt": null` can succeed there, which matches the manual test where “Update User Group actually worked” with `updatedAt: null`.

**Spec/contract alignment**

- Spec FR-005, FR-006, FR-010, FR-013, FR-016: “required updatedAt” for optimistic locking; “value from GET or null if never updated” is the intended client behaviour. Contracts (e.g. tenants-api.md) say “updatedAt (required)” but do not explicitly state that the **value** may be null when the entity has never been updated.

---

### 1.2 Concurrency (409) when client sends the value from GET

**Observed**

- After GET tenant with `updatedAt: "2026-03-09T08:34:50.000000"` (or similar), sending that same value in PUT or PATCH status still returns `409` with `TENANT_CONCURRENCY` (“Tenant was updated by another user”).
- Similar behaviour reported for tenant status and update user/group when sending the exact `updatedAt` from GET.

**Possible causes (to be resolved in implementation)**

1. **Stale token / different scope**: If the token expired or a different user/tenant context is used between GET and PUT, the 409 might be from a different code path (e.g. 403 returned as 409 in some edge case) — unlikely but worth ruling out.
2. **Datetime comparison**: Backend compares `tenant.updated_at != body.updatedAt` (and equivalent for user, group, role). If the API serializes `updatedAt` with a different precision (e.g. microseconds) or timezone (naive vs aware) than the DB or Pydantic parsing, the comparison can be false-negative (mismatch even when logically equal). LDM specifies UTC; serialization format (ISO 8601 with/without Z) and normalization in comparison are not fully specified.
3. **Multiple updates**: If the user performed another update between GET and the second PUT, the row’s `updated_at` changes and 409 is correct. The manual test guide should clarify “use the **latest** GET result immediately before this PUT/PATCH.”

**Ambiguity**

- Whether comparison must be exact (microsecond) or normalized (e.g. truncate to microseconds, both in UTC) is not specified; this can cause subtle 409s after fixes for null.

---

### 1.3 String `"null"` and invalid literals

**Observed**

- Body `"updatedAt": "null"` (string) → validation error “input is too short” / “valid datetime or date”. The guide says “send null or omit”; clients might send the literal string `"null"` by mistake.
- Body `"updatedAt": "value"` → same.

**Clarification**

- Spec and contracts should state that `updatedAt` must be either a valid ISO 8601 datetime or JSON `null`, not the string `"null"`. No schema change needed beyond accepting `null`; validation message can stay as-is for invalid strings.

---

### 1.4 User Group Update: works once, then 409

**Observed**

- First PUT user group with `updatedAt: null` → 200 OK. Second PUT with a new name and again `updatedAt: null` → 409 `GROUP_CONCURRENCY`. After a successful update, the row’s `updated_at` is set; the client must use the **new** `updatedAt` from the previous response (or a fresh GET) for the next update. So the second request should have sent the `updatedAt` returned by the first PUT (or GET after first PUT), not `null`. This is correct behaviour; the manual test guide should spell out “after any successful update, use the updatedAt from that response (or a new GET) for the next update.”

---

### 1.5 User Group Status / Role Update: 403 AUTH_TOKEN_INVALID and 400 ROLE_DEACTIVATE_DEPENDENCIES

**Observed**

- User Group Status (PATCH) and Update Role (PUT) sometimes returned `AUTH_TOKEN_INVALID` (“Invalid or expired token.”). Role Status returned `ROLE_DEACTIVATE_DEPENDENCIES` with `activeGroupCount: 2` when deactivating a role that is assigned to active groups.

**Analysis**

- **AUTH_TOKEN_INVALID**: Likely token expiry or wrong token between requests. Not an API contract bug; the manual test guide should remind users to refresh the token (e.g. re-login) and use the same token for the sequence. Optional: add a short “Token expired?” subsection.
- **ROLE_DEACTIVATE_DEPENDENCIES**: Per spec and FRD, deactivating a role must be blocked when the role is assigned to active groups; 400 with `details.activeGroupCount` is correct. The manual test guide already notes “400 with details.activeGroupCount if role is assigned to active groups”; no API change, only clarity in the guide.

---

### 1.6 Missing manual test sections in MANUAL_TEST_GUIDE.md

**Gaps**

- **Permissions API**: The guide has a short “Test Permissions API (System Admin only)” (GET with expected 200/403) but no step-by-step section with:
  - Exact request (method, URL, headers, query params: pageNumber, pageSize, optional search, isActive).
  - Example response shape (items, totalCount, pageNumber, pageSize, totalPages; item fields per permissions-api.md).
  - Example of 403 body (errorCode, message) when not System Admin.
- **Audit Logs API**: The guide has “Test Audit Logs API” with a short expected 200 and optional query params but no:
  - Full request (method, URL, headers, query params: pageNumber, pageSize, entityName, entityId, actionType, changedBy, startDate, endDate, tenantId).
  - Example response shape (items with auditId, entityName, entityId, actionType, oldValue, newValue, changedAt, changedBy, tenantId; totalCount, pageNumber, pageSize, totalPages).
  - Scenarios: Tenant Admin (tenant-scoped only), System Admin (all or filter by tenantId).

These should be added so that Permissions and Audit Logs are manually testable to the same level as Tenants, Users, User Groups, and Roles.

---

### 1.7 Inconsistency between entities: optional vs required `updatedAt`

**Current state**

- **Tenant**: TenantUpdate, TenantStatusUpdate → `updatedAt: datetime = Field(...)` (required).
- **User**: UserUpdate, UserStatusUpdate → `updatedAt: datetime = Field(...)` (required).
- **User Group**: UserGroupUpdate → `updatedAt: Optional[datetime] = Field(...)`; UserGroupStatusUpdate → `updatedAt: datetime = Field(...)`.
- **Role**: RoleUpdate, RoleStatusUpdate → `updatedAt: Optional[datetime] = Field(...)`.

So tenant and user never accept null; user group update accepts null but status does not; role accepts optional in schema. The spec and FRD treat all entities the same: “updatedAt from GET or null if never updated.” The implementation should be aligned so that every update/status body accepts `Optional[datetime]` (value from GET or null).

---

## 2. Ambiguities (present or that may arise after changes)

### 2.1 `updatedAt` semantics in request

- **Current**: Spec says “required updatedAt” and “value from GET or null if never updated.” Contracts say “updatedAt (required).”
- **Ambiguity**: Whether “required” means (a) the **field** must be present in the JSON body (and value may be null), or (b) the value must be a non-null datetime. For entities that may have never been updated (LDM: UpdatedAt nullable), (a) is the intended behaviour.
- **Recommendation**: Clarify in spec and contracts: “updatedAt: required in request body; value must be the current row’s UpdatedAt from the last GET (or null if GET returned null / entity never updated).”

---

### 2.2 Datetime format and timezone in API

- **Current**: LDM states UTC for timestamps. Response bodies use Python serialization (e.g. ISO format with or without trailing Z).
- **Ambiguity**: (1) Whether responses must use a single canonical form (e.g. ISO 8601 with Z). (2) Whether concurrency comparison must normalize to UTC and to a defined precision (e.g. microseconds) to avoid 409 when client sends back the same logical instant. (3) Whether `startDate`/`endDate` in audit-logs are inclusive/exclusive.
- **Recommendation**: Specify in contracts (or spec) that all datetimes are UTC and recommend ISO 8601 with Z for responses; state that optimistic locking compares UpdatedAt in a normalized form (e.g. UTC, microsecond precision). For audit filters, state inclusive start and exclusive end (or both inclusive) to avoid off-by-one.

---

### 2.3 Omit vs send `null` for `updatedAt`

- **Current**: Manual test guide says “send null or omit” for updatedAt when GET returned null.
- **Ambiguity**: If the schema makes `updatedAt` optional (Optional[datetime] = None), omitting the field and sending `"updatedAt": null` both result in body.updatedAt = None. If the schema requires the field to be present (e.g. for strict API contracts), then “omit” would be invalid. Current Pydantic behaviour: omit and null both yield None when default is None.
- **Recommendation**: Decide whether the API contract requires the **key** to be present (so “omit” is invalid) or allows omit. Document in contracts and manual test guide. Prefer “send null when GET returned null; may omit if implementation treats omit as null” for consistency with “value from GET or null.”

---

### 2.4 Permission required for GET audit-logs

- **Current**: audit_logs route uses `require_permission("TENANT_VIEW")`. Contract says “authorized administrative role (per FRD §5.6.5).”
- **Ambiguity**: FRD §5.6.4–5.6.5 may imply a dedicated audit-view permission or “any admin”; using TENANT_VIEW is an implementation choice. If a future permission (e.g. AUDIT_VIEW) is added, behaviour might change.
- **Recommendation**: Document in spec/contract which permission(s) gate GET audit-logs so manual tests and frontend use the correct scope.

---

### 2.5 Role Status 400 and “active groups”

- **Current**: 400 with ROLE_DEACTIVATE_DEPENDENCIES and details.activeGroupCount when the role is in GROUP_ROLES for active groups. Spec and FRD align.
- **Ambiguity**: Whether “active groups” means (a) groups where IsActive = true, or (b) groups that have at least one active user. LDM and current implementation use (a). If product intent is (b), behaviour would change.
- **Recommendation**: Keep (a) unless FRD is updated; state in spec that “active groups” for this check means groups with IsActive = true.

---

### 2.6 Duplicate permissionIds on Role Update

- **Observed**: Manual test sent permissionIds with duplicates (same UUID repeated). Spec says “at least one permission”; uniqueness of permissionIds is not explicitly specified.
- **Ambiguity**: Whether the API must accept duplicate permissionIds and deduplicate, or return 400. Implementation may either deduplicate or validate; both are defensible.
- **Recommendation**: Specify in contract: either “duplicate permissionIds are allowed and treated as a set” or “duplicate permissionIds return 400.” Update manual test guide to use a deduplicated list to avoid implementation-dependent behaviour.

---

## 3. Summary table (problems)

| # | Area | Problem | Likely fix (for plan) |
|---|------|--------|------------------------|
| 1 | Schema | updatedAt required (non-optional) for tenant/user/user-group status (and possibly role) → client cannot send null | Allow Optional[datetime] = None for all update/status bodies |
| 2 | Concurrency | 409 even when client sends the same updatedAt as GET | Normalize datetime in comparison (UTC, precision); document “use latest GET” in guide |
| 3 | Guide | String "null" / invalid literals for updatedAt | Document: send JSON null or valid ISO datetime, not string "null" |
| 4 | Guide | User group: second update must use new updatedAt | Add note: after any update, use updatedAt from that response or fresh GET |
| 5 | Guide | Token expiry on some requests (AUTH_TOKEN_INVALID) | Add “refresh token / re-login” reminder; optional “Token expired?” subsection |
| 6 | Guide | Permissions API | Add full manual test section (request, query, response shape, 403 example) |
| 7 | Guide | Audit Logs API | Add full manual test section (request, filters, response shape, Tenant vs System Admin) |
| 8 | Consistency | updatedAt optional vs required differs by entity | Align all update/status schemas to Optional[datetime] per spec |

---

## 4. References

- **Spec**: [spec.md](./spec.md)  
- **Manual test guide**: [MANUAL_TEST_GUIDE.md](./MANUAL_TEST_GUIDE.md)  
- **Contracts**: [contracts/](./contracts/) (tenants, users, user-groups, roles, permissions-api, audit-logs-api)  
- **FRD**: `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§5.1–5.6)  
- **LDM**: `ref_docs/Logical_Data_Model.md` (UpdatedAt nullable on relevant tables)  
- **Backend schemas**: `backend/app/schemas/` (tenant.py, user_mgmt.py, user_group.py, role.py)  
- **Backend services**: `backend/app/services/` (tenant_service, user_service, user_group_service, role_service)  
- **Backend routes**: `backend/app/api/v1/` (tenants, users, user_groups, roles, permissions, audit_logs)
