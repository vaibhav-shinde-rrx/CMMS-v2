# Research: User Management REST API Layer (007)

**Feature**: 007-user-management-api  
**Date**: 2026-03-08  
**Source**: [spec.md](./spec.md), [FRD](../../ref_docs/CMMS_User_Management_FRD.md), [LDM](../../ref_docs/Logical_Data_Model.md)

## Scope

No NEEDS CLARIFICATION remained in the spec. This document records design decisions and best practices for implementation.

---

## 1. TenantCode Generation

**Decision**: Generate TenantCode on tenant create in the service layer using a unique, URL-safe, short string (e.g. prefix + random segment or slug from name + short hash). Store in `tenants.tenant_code`; return in create response only; never accept in request or update.

**Rationale**: FRD Assumption 8 and LDM require system-generated TenantCode; caller must not supply it. Uniqueness is enforced by DB unique constraint; generation must avoid collisions (random component or retry on conflict).

**Alternatives considered**: UUID-only (readable but long); sequential id (exposes growth). Chosen: short readable code (e.g. 6–10 chars) or UUID truncated for stability; implementation may use `secrets.token_urlsafe(6)` with uniqueness check or slug-from-name + suffix.

---

## 2. Pagination Contract

**Decision**: All list endpoints use mandatory query params `pageNumber` (1-based) and `pageSize` (max 100). Response body includes list of items plus metadata: `totalCount`, `pageNumber`, `pageSize`, `totalPages` (or equivalent). Default sort: `CreatedAt DESC`. Page size &gt; 100 → 400 or clamp to 100 per FRD.

**Rationale**: FRD and spec require mandatory pagination and pageSize max 100; default sort CreatedAt DESC. Consistent shape across tenants, users, user-groups, roles, permissions (and audit-logs if in scope) simplifies client handling.

**Alternatives considered**: Cursor-based pagination (not in FRD; can be added later); offset-only without totalCount (FRD implies list length for UX). Chosen: pageNumber + pageSize + totalCount to align with FRD and spec.

---

## 3. Default Filter: isActive (Tenants)

**Decision**: For GET /api/v1/tenants, when query param `isActive` is omitted, return only rows where `IsActive = true`. When `isActive=false` is passed, return only inactive; when `isActive=true` explicitly, return only active. Do not support “all” via query if FRD does not require it; otherwise allow a third value or omit for “all” per product decision. Spec and FRD §5.1.3: “when isActive is omitted, only active tenants are returned.”

**Rationale**: FRD §5.1.3 explicitly defines default behavior. Prevents accidental exposure of inactive tenants in default list.

**Alternatives considered**: Omitting isActive returns all (rejected; conflicts with FRD). Chosen: omit = active only; explicit false = inactive only.

---

## 4. Dependency Checks on Deactivation

**Decision**: Tenant deactivation: before setting `IsActive = false`, check (1) no USERS with IsActive = true linked via TENANT_USERS to this tenant, (2) no USER_GROUPS with IsActive = true for this tenant, (3) no ROLES with IsActive = true for this tenant. If any exist, return 400 with structured body (errorCode, message, and details object with counts: e.g. activeUserCount, activeGroupCount, activeRoleCount). User group deactivation: check no active USER_GROUP_USERS; 400 details e.g. activeUserCount. Role deactivation: check no active GROUP_ROLES; 400 details e.g. activeGroupCount.

**Rationale**: FRD §5.1.6, §5.3.6, §5.4.6 require dependency checks; 400 with dependency details. Prevents orphaned or inconsistent state.

**Alternatives considered**: Soft-cascade (deactivate children automatically) — rejected; FRD requires explicit block. Chosen: read-only checks; return 400 with clear message.

---

## 5. Audit Write Pattern

**Decision**: Reuse existing audit service (006). After successful commit of create/update/status, write one audit record per logical action. Use LDM canonical ActionType only (e.g. TENANT_CREATE, USER_UPDATE, GROUP_MEMBER_ADDED, ROLE_PERMISSION_REMOVE). EntityName, EntityId, OldValue, NewValue (JSON snapshots; exclude password and PasswordHash). ChangedBy from JWT (current user); TenantId from entity or JWT. For group membership changes: one audit row per add/remove (GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED). For role permission changes: ROLE_PERMISSION_ASSIGN, ROLE_PERMISSION_REMOVE.

**Rationale**: Spec and FRD require audit for all create/update/status; LDM lists canonical values. Single service ensures consistent format and no credential leakage.

**Alternatives considered**: Per-field audit (heavier); no audit (rejected). Chosen: one record per logical operation; diff in OldValue/NewValue as needed.

---

## 6. Structured Error Response

**Decision**: All error responses use a JSON body with at least `errorCode` (string) and `message` (string). For dependency-blocked deactivation (400), `details` MUST be present with counts or types (e.g. activeUserCount, activeGroupCount, activeRoleCount for tenant; activeUserCount for group; activeGroupCount for role). HTTP status: 401 (auth), 403 (permission), 404 (not found or out-of-scope), 400 (validation/dependencies), 409 (duplicate/concurrency). errorCode examples: TENANT_DUPLICATE_NAME, TENANT_DEACTIVATE_DEPENDENCIES, USER_DUPLICATE_EMAIL, ROLE_INVALID_PERMISSION.

**Rationale**: Spec clarification: 400 dependency responses must include structured details for client UX. 404 for out-of-scope GET-by-id (see §10).

---

## 7. Tenant Isolation for List/Scope

**Decision**: Tenant-scoped list endpoints (users, user-groups, roles) accept an optional query param `tenantId`. When omitted, use JWT tenant_id. When `tenantId` is present and caller is System Admin, return that tenant’s users/groups/roles; Tenant Admin MUST ignore `tenantId` and always see only JWT tenant. Tenant list: System Admin sees all tenants; Tenant Admin sees only JWT tenant (no tenantId param for tenant list).

**Rationale**: Spec clarification (Session 2026-03-08): System Admin may list any tenant’s data via optional tenantId; Tenant Admin only JWT tenant. JWT carries tenant_id and is_system_user.

**Alternatives considered**: Always filter by JWT tenant (would block System Admin from cross-tenant list). Chosen: optional tenantId for System Admin on user/group/role lists per FRD and spec.

---

## 8. Permission Enforcement

**Decision**: Each protected route depends on a permission key (e.g. TENANT_VIEW, USER_CREATE). Use existing require_permission dependency (006). Route handler runs only after JWT validation and permission check; 403 if permission missing. Permission keys are from MODULE_PERMISSIONS; user’s effective permissions derived from User → UserGroups → GroupRoles → Roles → RoleModulePermissions → ModulePermissions (active only).

**Rationale**: FRD and spec require permission checks at API level. Phase 3 already provides get_current_user and require_permission.

**Alternatives considered**: Service-layer-only checks (rejected; constitution requires API-layer enforcement). Chosen: dependency at route level.

---

## 9. Audit Log Retrieval (In Scope)

**Decision**: Implement GET /api/v1/audit-logs in this phase. Query params: pageNumber, pageSize (max 100), entityName, entityId, actionType, changedBy, startDate, endDate, tenantId. Tenant Admin: filter by tenant_id from JWT. System Admin: may filter by tenantId or see all. Response includes total count (per list contract). Permission: authorized administrative roles per FRD §5.6.5.

**Rationale**: Spec clarification (Session 2026-03-08): GET audit-logs is in scope for this phase.

**Alternatives considered**: Defer to later (rejected per clarify). Chosen: implement with other User Management APIs.

---

## 10. GET-by-Id Out-of-Scope: 404 Not 403

**Decision**: For GET /tenants/{id}, GET /users/{id}, GET /user-groups/{id}, GET /roles/{id}: when the entity exists but is outside the caller’s authorized scope (e.g. Tenant Admin requests another tenant’s user), return 404 (not 403). Do not reveal existence of out-of-scope entities.

**Rationale**: Spec clarification: return 404 so existence is not revealed; avoids information leakage across tenants.

**Alternatives considered**: 403 when out-of-scope (would reveal entity exists). Chosen: 404 for both not-found and out-of-scope.
