# Phase 2 — Data Layer: Models, Migrations, Repo & Seed

**Feature:** Align backend with the Logical Data Model and FRD: add SQLModel/ORM models for User Management (Tenants, Users, UserGroups, Roles, ModulePermissions, mapping tables, AuditLog), Alembic migrations (async-compatible), repository layer pattern, and idempotent init/seed (default roles, optional superuser). Schema includes auth-ready fields (e.g. password_hash, partial okta_user_id index) and audit_log with ActionType/EntityName enums.

**Dependencies:** Phase 1 done (FastAPI app, Docker, no DB yet or minimal DB).

**Output artifacts:** `.specify/specs/002-data-layer/spec.md`, `plan.md`, `tasks.md`. Alembic revisions in `backend/alembic/versions/`; models in `backend/app/models/`; repo layer and `init_db()` (or equivalent).

**Reference:** Constitution. **FRD:** `ref_docs/CMMS – User Management Module – FRD 1.pdf` (audit, auth context). **Logical Data Model:** `ref_docs/Logical+Data+Model 1.pdf` (tables, indexes, AUDIT_LOG, ActionType/EntityName).

---

## Input reference

| Step    | FRD | Data model | Constitution | Design system | Figma | Other |
|---------|-----|------------|--------------|---------------|-------|-------|
| Specify | **Yes** (audit §5.x, auth refs) | **Yes** (LDM PDF) | **Yes** | No | No | — |
| Clarify | Yes (if asked) | Yes (if asked) | Yes | No | No | **Spec** |
| Plan    | Optional | **Yes** | **Yes** | No | No | **Spec** |
| Tasks   | No | Optional | No | No | No | **Spec**, **Plan** |
| Implement | No | No | No | No | No | **Tasks**, **Spec** |

---

## Step 1: Specify

**Command:** `/speckit.specify`  
**When:** After Phase 1. Attach or @-mention FRD and Logical Data Model when running specify.

**Prompt to paste:**

> /speckit.specify
>
> I am implementing the data layer for the CMMS User Management module. The constitution is at `.specify/memory/constitution.md`. The FRD is at `ref_docs/CMMS – User Management Module – FRD 1.pdf` (audit and auth context). The Logical Data Model is at `ref_docs/Logical+Data+Model 1.pdf` — use it for table definitions, column types, indexes, AUDIT_LOG, and ActionType/EntityName. Phase 1 (scaffold, Docker, health) is done. This spec is **schema + ORM + repo + seed only**; no login API or business APIs yet.
>
> ### What I'm Building
>
> **1. Database schema (Alembic)**  
> Migrations that create, in order: TENANTS (with case-insensitive unique on name/code per LDM); USERS (UserId, Email, PasswordHash nullable for own JWT, OktaUserId with partial unique index WHERE okta_user_id IS NOT NULL, FirstName, LastName, IsActive, IsSystemUser, audit/lockout fields as in LDM); USER_GROUPS, ROLES, MODULE_PERMISSIONS; mapping tables TENANT_USERS, USER_GROUP_USERS, GROUP_ROLES, ROLE_MODULE_PERMISSIONS; AUDIT_LOG (AuditLogId, ActionType, EntityName, EntityId, OldValue/NewValue JSONB, ChangedAt, ChangedBy, TenantId nullable). All indexes and FKs per LDM. Migrations reversible; no breaking changes to existing columns if any already exist.
>
> **2. ORM and enums**  
> SQLModel/SQLAlchemy models in `backend/app/models/` for every table above. Python enums for ActionType and EntityName per LDM (e.g. TENANT_CREATED, USER_LOGIN, USER_LOGOUT, TENANT, USER, USER_GROUP, ROLE, MODULE_PERMISSION, ROLE_MODULE_PERMISSION). AuditLog model uses these enums; document that OldValue/NewValue must never contain PasswordHash. Export all models and enums from `models/__init__.py`.
>
> **3. Async DB and session**  
> Async SQLAlchemy engine and session; dependency-injectable session. Alembic configured for async, wired to the models package. Backend runs migrations on startup (e.g. prestart or entrypoint).
>
> **4. Repository layer**  
> Introduce a repository pattern (e.g. `backend/app/repositories/` or per-entity) for Tenant, User, UserGroup, Role, ModulePermission (and mappings as needed). Repositories use the injectable session; no business logic in repos — only CRUD and queries. Services will use repos in Phase 3–4.
>
> **5. init_db / seed**  
> Idempotent `init_db()` (or equivalent): create default roles (e.g. admin, user) and optionally a default superuser if configured. No duplicate inserts; safe to run on every startup or via a script.
>
> **6. Health**  
> `GET /ready` must check DB connectivity (e.g. simple query or connection check). Phase 1 may have stubbed ready; this phase makes ready reflect real DB.
>
> ### User Stories
>
> - **As a developer**, I run `alembic upgrade head` and get the full User Management schema; I can import models and enums and use repositories in code.
> - **As a deployer**, I start the stack and migrations run; ready succeeds when Postgres is up; seed creates default roles without failing on re-run.
>
> ### Success Criteria
>
> - [ ] All LDM tables and indexes implemented in migrations; order and reversibility correct.
> - [ ] ORM models and ActionType/EntityName enums match LDM; exported from models package.
> - [ ] Async session and Alembic async; migrations run on backend startup.
> - [ ] Repository layer in place for core entities; session injectable.
> - [ ] init_db/seed idempotent; default roles (and optional superuser) created.
> - [ ] GET /ready checks DB and returns 200 when DB is reachable.
>
> ### Out of Scope
>
> - Login API, JWT, or any auth logic (Phase 3).
> - Tenant/User/Group/Role/Permission REST APIs (Phase 4).
> - Writing audit log rows from application (repos/models ready; writing in Phase 3–4).

---

## Steps 2–7 (summary)

- **Clarify:** FRD + LDM + Spec when agent asks about schema or enums.
- **Plan:** Constitution + Spec + LDM; order: migrations → models/enums → session/repos → seed → ready.
- **Tasks:** Spec + Plan; one task group per migration batch and per layer (models, repos, seed).
- **Implement:** Tasks + Spec; run `alembic upgrade head` and verify ready and seed.

---

## Verification

- [ ] All LDM tables and indexes present; alembic upgrade/downgrade work.
- [ ] Models and enums in `backend/app/models/`; AuditLog and User match LDM.
- [ ] Async session and repositories used; ready checks DB.
- [ ] init_db/seed idempotent; default roles (and optional superuser) exist.
