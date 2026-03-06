# Spec Order and Index — User Management

This document defines the **canonical implementation order** for the User Management specs. Auth is **own JWT** (no Okta, no mock). Execute specs in the order below.

---

## Canonical implementation order

| Step | Spec file | Purpose |
|------|-----------|--------|
| 1 | **1. spec-005-remove-mock-auth.md** | Remove mock auth layer (AUTH_MODE, X-Mock-User-Role, mock branch in get_current_user). Preserve get_current_user and require_permission interface for Spec 006. |
| 2 | **2. spec-005a-db-migrations-for-auth-and-audit.md** | DB migrations for v3 data model: add_users_password_hash, change_okta_user_id_to_partial_index, add_audit_log_table, add_tenant_ci_unique_indexes. Schema only; no auth or audit logic. |
| 2b | **2b. spec-005b-audit-orm-and-enums.md** | Audit log ORM and enums: SQLAlchemy model for audit_log, ActionType and EntityName enums per LDM v3/FRD, model registration. No new migrations; no audit-writing logic. Implement before 006 so login and APIs can write audit rows. |
| 3 | **3. spec-006-own-auth-and-authorization.md** | Own JWT auth: login API (email + password → JWT), JWT validation, get_current_user from token, require_permission, GET /users/me. Depends on 005a (migrations applied). FRD and data model refs per gaps-and-strategies/003. |
| 4 | **4. spec-007-tenant-apis.md** | Tenant Management APIs (list, create, get, update, status). |
| 4b | **4b. spec-016-frd-ldm-alignment.md** | FRD/LDM alignment: user lockout columns, audit_log TenantId, auth lockout and audit behaviour. Run after Tenant APIs; see ref_docs/docs/latest/GAPS-AND-RECOMMENDATIONS.md. |
| 5 | **5. spec-008-user-apis.md** | User Management APIs. |
| 6 | **6. spec-009-group-apis.md** | User Group Management APIs. |
| 7 | **7. spec-010-role-apis.md** | Role Management APIs. |
| 8 | **8. spec-011-permission-api.md** | Permission list API (System Admin only). |
| 9 | **9. spec-012-ci-documentation.md** | CI (GitHub Actions), MkDocs, ADR-001, scripts. Can run in parallel with 4–8. |
| 10 | **10. spec-013-frontend-login-and-shell.md** | Frontend: own login (email/password → POST /auth/login), JWT in memory, shell layout, dashboard with GET /users/me. |
| 11 | **11. spec-014-frontend-figma.md** | Frontend from Figma Make: Tenant/User/Group/Role/Permission/Audit screens wired to APIs (007–011). |
| 12 | **12. spec-015-backend-testing.md** | Backend pytest suite for 007–011; coverage ≥ 80%. |

**Core sequence:** 005 (remove mock) → **005a (DB migrations)** → **005b (audit ORM + enums)** → 006 (own auth) → 007 (Tenant APIs) → **016 (FRD/LDM alignment)** → 008 → 009 → 010 → 011 (APIs); then 012 (CI), 013 (frontend login/shell), 014 (frontend Figma), 015 (backend testing).

---

## Figma Make design (for Spec 014)

- **URL:** https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface  
- **File key:** `v8mznlVYCEG66BxD6UVqK2`  
- **Node id (root):** `0:1` — use with Figma MCP `get_design_context` (do not use `get_metadata`; it is not supported for Make files).

---

## Removed / superseded

- **Mock auth (spec-005a-mock-auth-for-development):** Replaced by Spec 005 (remove mock) and Spec 006 (own auth). Mock layer is removed; no development-only mock mode.
- **Okta (spec-005-okta-auth-permissions, spec-006-frontend-okta-flow):** Superseded by Spec 006 (own auth) and Spec 013 (frontend login with own auth). Okta is not used.

---

## Spec flow (speckit)

Each spec file follows the same flow: **Specify** → **Clarify** (optional) → **Plan** → **Tasks** → **Analyze** (optional) → **Checklist** (optional) → **Implement**. Use the Input reference table and prompts in each spec file when running `/speckit.specify`, `/speckit.clarify`, `/speckit.plan`, `/speckit.tasks`, etc.
