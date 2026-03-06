# Phase 4 — Backend APIs: Tenant, User, Group, Role, Permission

**Feature:** REST APIs for User Management per FRD §5.1–5.5: Tenant CRUD and status, User CRUD and status (tenant-scoped, groupIds), User Group CRUD and status (roleIds), Role CRUD and status (permissionIds), Permission list (System Admin only). Permission enforcement, tenant isolation, 409/400/403, audit log for all mutations.

**Dependencies:** Phase 3 done (auth, get_current_user, require_permission, GET /users/me).

**Output artifacts:** `.specify/specs/004-backend-apis/spec.md`, `plan.md`, `tasks.md`. You may split into sub-specs (004a-tenants, 004b-users, etc.) if the agent or plan suggests it; this prompt defines the full scope.

**Reference:** Constitution. **FRD:** `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§5.1 Tenant, §5.2 User, §5.3 User Group, §5.4 Role, §5.5 Permission). **Logical Data Model:** `ref_docs/Logical+Data+Model 1.pdf` (all UM tables).

---

## Input reference

| Step    | FRD | Data model | Constitution | Design system | Figma | Other |
|---------|-----|------------|--------------|---------------|-------|-------|
| Specify | **Yes** (§5.1–5.5) | **Yes** (all UM tables) | **Yes** | No | No | — |
| Clarify | Yes (if asked) | Yes (if asked) | Yes | No | No | **Spec** |
| Plan    | Optional | Optional | **Yes** | No | No | **Spec** |
| Tasks   | No | No | Optional | No | No | **Spec**, **Plan** |
| Implement | No | No | No | No | No | **Tasks**, **Spec** |

---

## Step 1: Specify

**Command:** `/speckit.specify`  
**When:** After Phase 3. Attach FRD and LDM.

**Prompt to paste:**

> /speckit.specify
>
> I am building the User Management REST API layer for the CMMS. The constitution is at `.specify/memory/constitution.md`. The FRD is at `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§5.1 Tenant Management, §5.2 User Management, §5.3 User Group Management, §5.4 Role Management, §5.5 Permission). The Logical Data Model is at `ref_docs/Logical+Data+Model 1.pdf`. Phase 3 (auth, JWT, get_current_user, require_permission) is done. Ensure each API aligns with the corresponding FRD section and LDM tables.
>
> ### What I'm Building
>
> **1. Tenant APIs (FRD §5.1)**  
> GET /api/v1/tenants — list, paginated (pageNumber, pageSize max 100), search (TenantName), isActive. POST /api/v1/tenants — create (tenantName, tenantCode, description); TenantName/TenantCode unique (case-insensitive per LDM); 409 on duplicate. GET /api/v1/tenants/{tenantId} — details. PUT /api/v1/tenants/{tenantId} — update (tenantName, description; TenantCode immutable); 409 on UpdatedAt conflict. PATCH /api/v1/tenants/{tenantId}/status — activate/deactivate; 400 if dependencies (active users, groups, roles) exist. Permissions: TENANT_VIEW, TENANT_CREATE, TENANT_UPDATE, TENANT_STATUS. Audit: TENANT_CREATED, TENANT_UPDATED, TENANT_STATUS_CHANGED.
>
> **2. User APIs (FRD §5.2)**  
> GET /api/v1/users — list, tenant-scoped, paginated, search (name/email), isActive, optional groupId. POST /api/v1/users — create (firstName, lastName, email, tenantId, groupIds at least one); email globally unique → 409. PUT /api/v1/users/{userId} — update (firstName, lastName, groupIds; email immutable); 409 on conflict. PATCH /api/v1/users/{userId}/status. GET /api/v1/users/{userId} — details with groups and derived roles. Permissions: USER_VIEW, USER_CREATE, USER_UPDATE, USER_STATUS. Tenant isolation from JWT. Audit: USER_CREATED, USER_UPDATED, USER_STATUS_CHANGED, USER_GROUP_ASSIGNED/REMOVED.
>
> **3. User Group APIs (FRD §5.3)**  
> GET /api/v1/user-groups — list, tenant-scoped, paginated, search, isActive. POST /api/v1/user-groups — create (groupName, description, optional roleIds); groupName unique per tenant → 409. PUT /api/v1/user-groups/{groupId} — update (groupName, description, roleIds); 409 on conflict. PATCH /api/v1/user-groups/{groupId}/status — deactivate only if no active users in group → 400 else. GET /api/v1/user-groups/{groupId} — details with roles and user count. Permissions: GROUP_VIEW, GROUP_CREATE, GROUP_UPDATE, GROUP_STATUS. Audit: GROUP_* events.
>
> **4. Role APIs (FRD §5.4)**  
> GET /api/v1/roles — list, tenant-scoped, paginated, search, isActive. POST /api/v1/roles — create (roleName, description, permissionIds at least one); roleName unique per tenant; invalid/inactive permissionId → 400; 409 duplicate name. PUT /api/v1/roles/{roleId} — update (roleName, description, permissionIds); at least one permission. PATCH /api/v1/roles/{roleId}/status — deactivate only if no active GROUP_ROLES → 400 else. GET /api/v1/roles/{roleId} — details with permissions and group count. Permissions: ROLE_VIEW, ROLE_CREATE, ROLE_UPDATE, ROLE_STATUS. Audit: ROLE_* events.
>
> **5. Permission API (FRD §5.5)**  
> GET /api/v1/permissions — paginated list of MODULE_PERMISSIONS. **System Admin only** (IsSystemUser = true); non–System Admin → 403. No create/update/delete in this spec. Query params: pageNumber, pageSize (max 100), search (ModuleName/PermissionKey), isActive.
>
> **6. Cross-cutting**  
> All list endpoints: pagination mandatory, default sort CreatedAt DESC. Errors: structured body (errorCode, message); 409 duplicate/concurrency, 400 validation/dependencies, 403 permission, 401 auth, 404 not found. Audit: ActionType, EntityName, EntityId, OldValue/NewValue (no PasswordHash); ChangedBy from JWT; TenantId where applicable.
>
> ### User Stories
>
> - **As a System Admin**, I can manage tenants and call GET /permissions; I get 403 on permission list if not System Admin.
> - **As a Tenant Admin**, I can manage users, groups, and roles within my tenant; I cannot see or change other tenants' data.
> - **As a developer**, I get 409 on duplicate name/code/email, 400 on dependency blocks or invalid IDs, and 403 when I lack the required permission.
>
> ### Success Criteria
>
> - [ ] All five API areas implemented per FRD §5.1–5.5; permissions and tenant isolation enforced.
> - [ ] List endpoints paginated (pageSize max 100); create/update/status with correct validations and 409/400/403.
> - [ ] Audit log entries for all create/update/status changes; no PasswordHash in snapshots.
> - [ ] GET /permissions returns 200 for System Admin, 403 for others.
>
> ### Out of Scope
>
> - Frontend UI (Phase 5).
> - Permission create/update/activate (read-only list in this phase if FRD allows).

---

## Steps 2–7 (summary)

- **Clarify:** FRD + LDM + Spec when behaviour or validations are unclear.
- **Plan:** Constitution + Spec; order by dependency: Tenants → Users (need tenants) → Groups → Roles (need permissions) → Permissions (read-only). Or one plan covering all with clear task groups.
- **Tasks:** Spec + Plan; optionally one task group per API area.
- **Implement:** Tasks + Spec; verify each endpoint and permission/tenant/audit behaviour.

---

## Verification

- [ ] Tenant CRUD and status; 409/400/403 and audit.
- [ ] User CRUD and status; tenant-scoped; groupIds; 409 on duplicate email.
- [ ] User Group CRUD and status; 400 when deactivating with active users.
- [ ] Role CRUD and status; permissionIds; 400 when deactivating with active GROUP_ROLES.
- [ ] GET /permissions: 200 System Admin, 403 otherwise.
- [ ] All mutations produce correct audit entries.
