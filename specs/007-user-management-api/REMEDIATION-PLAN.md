# Phase 007b — User Management API Remediation (Speckit Flow)

**Does this plan suggest any changes to the FRD or Logical Data Model?**  
**No.**

All remediation is to **implementation** (request schemas, service-layer concurrency comparison, backend code), **documentation** (contracts, MANUAL_TEST_GUIDE.md), and **spec/contract clarifications** that document existing FRD and LDM intent (e.g. updatedAt may be null when never updated; datetimes UTC). No edits to `ref_docs/CMMS – User Management Module – FRD 1.pdf`, `ref_docs/CMMS_User_Management_FRD.md`, `ref_docs/Logical_Data_Model.md`, or `ref_docs/Logical+Data+Model 1.pdf` are proposed or required.

---

**Feature:** Remediate 007-user-management-api so all APIs behave per spec and FRD: request schemas accept `updatedAt` from GET or null when the entity was never updated (no 422 for valid null); concurrency comparison uses normalized datetime and correct None handling so clients do not get 409 when sending back the same logical instant; MANUAL_TEST_GUIDE.md includes full step-by-step sections for Permissions and Audit Logs and clearer guidance on updatedAt and token refresh; spec and contracts clarify updatedAt, datetime, and audit/permission semantics. APIs are ready for frontend integration with a complete, testable manual guide. No change to FRD or LDM; spec remains source of truth.

**Dependencies:** 007-user-management-api implemented (tenants, users, user-groups, roles, permissions, audit-logs). Phase 3 (auth, JWT, get_current_user, require_permission) done.

**Output artifacts:** `specs/007-user-management-api/spec.md` (clarifications only, no scope change), `plan.md`, `tasks.md`. Updated request schemas in `backend/app/schemas/` (tenant, user_mgmt, user_group, role); optional shared datetime-normalization helper in `backend/app/utils/`; concurrency logic in tenant, user, user_group, role services; updated contracts in `specs/007-user-management-api/contracts/`; updated `specs/007-user-management-api/MANUAL_TEST_GUIDE.md`. Optional: pytest additions for update/status with null, concurrency, permissions, audit-logs. All changes traceable to [PROBLEMS-AND-AMBIGUITIES.md](./PROBLEMS-AND-AMBIGUITIES.md).

**Reference:** Constitution (stack, testing). **FRD:** `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§5.1–5.6), `ref_docs/CMMS_User_Management_FRD.md`. **LDM:** `ref_docs/Logical_Data_Model.md`, `ref_docs/Logical+Data+Model 1.pdf`. **Spec:** [spec.md](./spec.md). **Problems:** [PROBLEMS-AND-AMBIGUITIES.md](./PROBLEMS-AND-AMBIGUITIES.md). **Contracts:** [contracts/](./contracts/).

---

## Input reference

| Step    | FRD | Data model | Constitution | Design system | Figma | Other |
|---------|-----|------------|--------------|---------------|-------|-------|
| Specify | **Yes** (§5.1–5.6, no change to FRD text) | **Yes** (LDM unchanged; align to existing UpdatedAt nullable) | **Yes** | No | No | **Spec 007**, **PROBLEMS-AND-AMBIGUITIES** |
| Clarify | Yes (if asked) | Yes (if asked) | Yes | No | No | **Spec** |
| Plan    | Optional | Optional | **Yes** | No | No | **Spec**, **PROBLEMS-AND-AMBIGUITIES** |
| Tasks   | No | No | Optional | No | No | **Spec**, **Plan** |
| Implement | No | No | No | No | No | **Tasks**, **Spec**, **Contracts**, **MANUAL_TEST_GUIDE** |

---

## Step 1: Specify

**Command:** `/speckit.specify`  
**When:** After 007-user-management-api is implemented and manual testing has revealed the issues in PROBLEMS-AND-AMBIGUITIES.md. Attach or @-mention FRD, LDM, spec 007, and PROBLEMS-AND-AMBIGUITIES.md when running specify.

**Prompt to paste:**

> /speckit.specify
>
> I am remediating the 007 User Management API so all endpoints behave per the existing spec and FRD/LDM. The constitution is at `.specify/memory/constitution.md`. The FRD is at `ref_docs/CMMS – User Management Module – FRD 1.pdf` (and `ref_docs/CMMS_User_Management_FRD.md`). The Logical Data Model is at `ref_docs/Logical_Data_Model.md` (and `ref_docs/Logical+Data+Model 1.pdf`). The current spec is at `specs/007-user-management-api/spec.md`. The problem list and ambiguities are at `specs/007-user-management-api/PROBLEMS-AND-AMBIGUITIES.md`. **No changes to FRD or LDM** — only implementation and documentation fixes and spec/contract clarifications that align with existing FRD and LDM.
>
> ### What I'm Building
>
> **1. Request schemas: allow updatedAt null when entity never updated**  
> Per LDM, UpdatedAt is nullable on tenants, users, user_groups, roles. The spec says "updatedAt from GET or null if never updated." Today, TenantUpdate, TenantStatusUpdate, UserUpdate, UserStatusUpdate, and UserGroupStatusUpdate use `updatedAt: datetime = Field(...)` so the client gets 422 when sending `"updatedAt": null`. Change all update and status-request schemas so updatedAt is `Optional[datetime] = None`: TenantUpdate and TenantStatusUpdate in `backend/app/schemas/tenant.py`; UserUpdate and UserStatusUpdate in `backend/app/schemas/user_mgmt.py`; UserGroupUpdate (ensure default None) and UserGroupStatusUpdate in `backend/app/schemas/user_group.py`; RoleUpdate and RoleStatusUpdate in `backend/app/schemas/role.py` (already Optional; ensure default None). Docstrings: "value from GET or null if never updated." So for every PUT/PATCH update or status, the client can send the current row's UpdatedAt from the last GET, or null when GET returned null.
>
> **2. Concurrency comparison: normalize datetime and handle None**  
> Services today compare `entity.updated_at != body.updatedAt`. When the client sends back the same instant from GET, serialization (precision, timezone) can make the comparison fail and return 409 incorrectly. Add a small shared helper (e.g. in `app/utils/`) that normalizes two datetimes for equality: both to UTC, truncate to microseconds (or a single defined precision). Use it in tenant, user, user_group, and role services wherever concurrency is checked. None handling: if both entity.updated_at and body.updatedAt are None, treat as match; if one is None and the other is not, treat as mismatch (409). Document in spec or contracts that optimistic locking compares UpdatedAt in normalized form (UTC, microsecond precision).
>
> **3. Contract clarifications (no FRD/LDM change)**  
> In specs/007-user-management-api/contracts/ for tenants, users, user-groups, roles: in the PUT and PATCH status request-body tables, state explicitly: "updatedAt: required in request body; value must be the current row's UpdatedAt from the last GET, or **null** if GET returned null (entity never updated)." In spec or a short "API conventions" subsection: all timestamps in request/response are UTC; responses use ISO 8601 (with Z recommended); optimistic locking compares in normalized form (UTC, microsecond). In audit-logs contract: state whether startDate/endDate are inclusive or exclusive (e.g. inclusive start, exclusive end); document which permission(s) gate GET audit-logs (e.g. TENANT_VIEW). In roles contract: state whether duplicate permissionIds in request are allowed (and deduplicated) or rejected with 400. In spec: "active groups" for role deactivate check means groups with IsActive = true (per LDM).
>
> **4. Manual test guide: Permissions API (full section)**  
> In MANUAL_TEST_GUIDE.md, add or expand a dedicated subsection for GET /api/v1/permissions (e.g. "8️⃣ Test Permissions API (System Admin only)"): method GET; URL {{BASE_URL}}/api/v1/permissions; headers Authorization Bearer {{TOKEN}}; query params pageNumber, pageSize (max 100), optional search, optional isActive. Expected 200: response shape — items (modulePermissionId, moduleName, permissionName, permissionKey, description, isActive, createdAt, updatedAt, createdBy, updatedBy), totalCount, pageNumber, pageSize, totalPages. Expected 403 when caller is not System Admin: body errorCode PERMISSION_DENIED, message "Only System Administrators can access the permission catalog." Note: use System Admin token for 200; use Tenant Admin or non–System Admin token for 403 test.
>
> **5. Manual test guide: Audit Logs API (full section)**  
> In MANUAL_TEST_GUIDE.md, expand "Test Audit Logs API" into a full section: method GET; URL {{BASE_URL}}/api/v1/audit-logs; headers Authorization Bearer {{TOKEN}}; query params pageNumber, pageSize (max 100), optional entityName, entityId, actionType, changedBy, startDate, endDate, tenantId (System Admin only). Expected 200: response shape — items (auditId, entityName, entityId, actionType, oldValue, newValue, changedAt, changedBy, tenantId), totalCount, pageNumber, pageSize, totalPages. Access rules: Tenant Admin sees only their tenant's logs; System Admin sees all (or filter by tenantId). Describe one scenario per role. Document which permission is required (e.g. TENANT_VIEW) so testers use a token with that permission.
>
> **6. Manual test guide: updatedAt and token clarity**  
> In MANUAL_TEST_GUIDE.md, for every update and status section (Tenant, User, User Group, Role): state explicitly that updatedAt must be a valid ISO 8601 datetime or JSON null — do not send the string "null" or placeholder text. Add a note: after any successful PUT or PATCH update, the next update or status change must use the updatedAt value returned by that response (or perform a new GET and use its updatedAt). Add a short "Token expired?" note: if you see AUTH_TOKEN_INVALID, re-run Login and replace {{TOKEN}}, then retry. For Role Status, keep or add: 400 with ROLE_DEACTIVATE_DEPENDENCIES and details.activeGroupCount when the role is assigned to active groups is expected; "active groups" means groups with IsActive = true (per LDM).
>
> **7. Automated tests (optional but recommended)**  
> Add or extend pytest for update/status: (a) body with updatedAt null when DB row has UpdatedAt NULL → 200 (or 409 only when concurrency applies); (b) body with updatedAt equal to current row after normalization → 200; (c) body with updatedAt different from current row → 409. Add tests for GET /permissions: 200 with System Admin token; 403 with non–System Admin token. Add tests for GET /audit-logs: tenant-scoped result for Tenant Admin; cross-tenant or filtered for System Admin.
>
> ### User Stories
>
> - **As a frontend developer**, I call PUT/PATCH with updatedAt from GET (or null when never updated) and get 200 when there is no concurrent update; I never get 422 for valid null.
> - **As a manual tester**, I follow MANUAL_TEST_GUIDE.md for tenants, users, user-groups, roles, permissions, and audit-logs with full request/response and access rules; I know when to send null, when to refresh the token, and when 400 for dependencies is expected.
> - **As a reviewer**, spec and contracts clearly state updatedAt semantics, datetime normalization, and audit/permission rules so implementation and frontend stay aligned.
>
> ### Success Criteria
>
> - [ ] All update/status request schemas accept updatedAt: null when entity was never updated; no 422 for valid null.
> - [ ] Concurrency check uses normalized datetime and None handling; no 409 when client sends back the same logical instant from GET.
> - [ ] MANUAL_TEST_GUIDE.md includes full Permissions and Audit Logs sections (request, params, response shape, 403/access rules).
> - [ ] Guide explains updatedAt (ISO or JSON null, not string "null"; use latest GET or last response after update) and token refresh; Role Status 400 for dependencies is clearly expected.
> - [ ] Spec and contracts explicitly allow null for updatedAt and document datetime normalization, audit filter/permission, and duplicate permissionIds (or reject) semantics.
> - [ ] (Optional) pytest covers update/status with null, concurrency, permissions 200/403, audit-logs scope.
> - [ ] Manual run-through of MANUAL_TEST_GUIDE.md: tenants, users, user-groups, roles, permissions, audit-logs all pass with correct status codes and response shapes per FRD and LDM.
>
> ### Out of Scope
>
> - Any change to FRD or Logical Data Model documents.
> - New API endpoints or new FRD requirements.
> - Frontend UI implementation (Phase 5).

---

## Steps 2–7 (summary)

- **Clarify:** FRD §5.1–5.6 + LDM (UpdatedAt nullable) + Spec 007 + PROBLEMS-AND-AMBIGUITIES when schema or concurrency behaviour is unclear.
- **Plan:** Constitution + Spec + PROBLEMS-AND-AMBIGUITIES; order: request schemas (tenant → user → user_group → role) → concurrency helper and service updates → contract/spec clarifications → MANUAL_TEST_GUIDE (Permissions, Audit Logs, updatedAt/token) → optional pytest.
- **Tasks:** Spec + Plan; one task group per area (schemas, concurrency, contracts, guide sections, optional tests).
- **Implement:** Tasks + Spec; verify each entity accepts null updatedAt and concurrency behaves; run manual test guide end-to-end; run pytest if added.

---

## Verification

- [ ] All update/status request schemas accept `updatedAt: null` when entity was never updated; no 422 for valid null.
- [ ] Concurrency check uses normalized datetime and None handling; GET → copy updatedAt → PUT/PATCH with that value (no other update in between) → 200.
- [ ] MANUAL_TEST_GUIDE.md includes full Permissions section (method, URL, headers, query, 200 shape, 403 body) and full Audit Logs section (method, URL, query, 200 shape, Tenant Admin vs System Admin scenarios).
- [ ] Guide states updatedAt = ISO datetime or JSON null (not string "null"); after any successful update use updatedAt from that response or new GET; Token expired? re-login and replace {{TOKEN}}; Role Status 400 with activeGroupCount is expected when role is in active groups.
- [ ] Spec and contracts: updatedAt may be null; datetimes UTC, optimistic lock normalized; audit startDate/endDate and permission for GET audit-logs documented; duplicate permissionIds and "active groups" clarified.
- [ ] (Optional) pytest: update/status with null and concurrency; permissions 200/403; audit-logs scope.
- [ ] Full manual run-through of MANUAL_TEST_GUIDE.md passes for tenants, users, user-groups, roles, permissions, audit-logs per FRD and LDM.
