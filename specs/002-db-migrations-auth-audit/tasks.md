# Tasks: CMMS User Management — Data Layer (Schema, ORM, Repositories, Seed)

**Input**: Design documents from `specs/002-db-migrations-auth-audit/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Organization**: Tasks grouped by user story for independent implementation and testing. Paths use repository root; backend under `backend/`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story (US1–US6)
- All tasks include exact file paths where applicable

## Path Conventions

- Backend: `backend/app/`, `backend/alembic/`, `backend/tests/`
- Models: `backend/app/models/`
- DB: `backend/app/db/` (session.py, init_db.py, repositories/)
- Config: `backend/app/core/config.py`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Dependencies and structure so Foundation can run

- [x] T001 Add asyncpg, sqlalchemy[asyncio], alembic to backend/pyproject.toml and run uv sync
- [x] T002 Ensure backend/app/db/repositories/ and backend/alembic/versions/ exist; create __init__.py under backend/app/db/repositories/ if missing
- [x] T003 [P] Uncomment and configure backend/alembic.ini (script_location=alembic, version_path_separator=os) per Alembic docs

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Config and async session so all user stories can use the DB layer

**CRITICAL**: No user story implementation can begin until this phase is complete

- [x] T004 Add DATABASE_URL to backend/app/core/config.py (required, from env); document in .env.example with placeholder postgresql+asyncpg://user:pass@host:5432/dbname
- [x] T005 Create backend/app/db/session.py with AsyncEngine (asyncpg), async_session_factory, and get_session async generator dependency; use DATABASE_URL from config

**Checkpoint**: Config and session ready; models and migrations can be added

---

## Phase 3: User Story 2 — Domain Model and Audit Enums (Priority: P1)

**Goal**: Every LDM table and audit enum defined in code; single source for Alembic and app; audit doc forbids PasswordHash in OldValue/NewValue.

**Independent Test**: Import backend.app.models; confirm all table models and ActionType/EntityName enums exist; read models docstring or audit_log module doc stating OldValue/NewValue must never contain PasswordHash.

- [x] T006 [P] [US2] Create backend/app/models/enums.py with ActionType and EntityName enums per data-model.md (TENANT_CREATED, USER_LOGIN, …; TENANT, USER, USER_GROUP, ROLE, MODULE_PERMISSION, ROLE_MODULE_PERMISSION)
- [x] T007 [P] [US2] Create backend/app/models/tenant.py with Tenant SQLModel table (all columns per data-model.md tenants table; UUID PK, case-insensitive uniqueness enforced in migration not model)
- [x] T008 [P] [US2] Create backend/app/models/user.py with User SQLModel table (all columns per data-model.md users table; password_hash and password_salt nullable; UUID PK)
- [x] T009 [P] [US2] Create backend/app/models/user_group.py with UserGroup SQLModel table per data-model.md
- [x] T010 [P] [US2] Create backend/app/models/role.py with Role SQLModel table per data-model.md
- [x] T011 [P] [US2] Create backend/app/models/module_permission.py with ModulePermission SQLModel table per data-model.md
- [x] T012 [P] [US2] Create backend/app/models/tenant_user.py with TenantUser SQLModel table per data-model.md
- [x] T013 [P] [US2] Create backend/app/models/user_group_user.py with UserGroupUser SQLModel table per data-model.md
- [x] T014 [P] [US2] Create backend/app/models/group_role.py with GroupRole SQLModel table per data-model.md
- [x] T015 [P] [US2] Create backend/app/models/role_module_permission.py with RoleModulePermission SQLModel table per data-model.md
- [x] T016 [P] [US2] Create backend/app/models/audit_log.py with AuditLog SQLModel table (ActionType, EntityName as enum values stored string; OldValue/NewValue JSONB); add module docstring stating OldValue and NewValue must never contain PasswordHash or other sensitive credentials
- [x] T017 [US2] Update backend/app/models/__init__.py to re-export all table models and enums from enums.py; expose shared metadata for Alembic

**Checkpoint**: Domain model and enums complete; Alembic can use metadata for autogenerate

---

## Phase 4: User Story 1 — Versioned, Reversible Schema (Priority: P1) — MVP

**Goal**: Alembic migrations create all tables in order with correct PKs, UQs (case-insensitive tenant name/code, partial unique okta_user_id), FKs, indexes; downgrade reverses cleanly.

**Independent Test**: Run alembic upgrade head on empty DB; verify all 10 tables and indexes; run alembic downgrade -1 (or to base); verify no broken state.

- [x] T018 [US1] Configure backend/alembic/env.py to use async-capable workflow, import metadata from backend.app.models, and run migrations (run_sync or equivalent so upgrade/downgrade work)
- [x] T019 [US1] Add backend/alembic/script.py.mako if missing; ensure version path is alembic/versions
- [x] T020 [US1] Create migration in backend/alembic/versions/ that creates tenants table with PK, unique indexes on LOWER(tenant_name) and LOWER(tenant_code), IDX(is_active); downgrade drops table
- [x] T021 [US1] Create migration that creates users table with PK, UQ(email), partial unique index on okta_user_id WHERE okta_user_id IS NOT NULL, IDX(is_active), IDX(is_system_user), IDX(last_login_at); created_by/updated_by FK to users; downgrade drops table
- [x] T022 [US1] Create migration that creates user_groups table with PK, FK tenant_id, UQ(tenant_id, group_name), indexes per data-model.md; downgrade drops table
- [x] T023 [US1] Create migration that creates roles table with PK, FK tenant_id, UQ(tenant_id, role_name), indexes per data-model.md; downgrade drops table
- [x] T024 [US1] Create migration that creates module_permissions table with PK, UQ(permission_key), UQ(module_name, permission_name), indexes; downgrade drops table
- [x] T025 [US1] Create migration that creates tenant_users, user_group_users, group_roles, role_module_permissions tables with PKs, FKs, UQs per data-model.md; downgrade drops all four
- [x] T026 [US1] Create migration that creates audit_log table with PK, FKs (changed_by, tenant_id), indexes (entity_name, entity_id), (entity_name), (changed_at), (changed_by); downgrade drops table

**Checkpoint**: Schema is versioned and reversible; backend can run migrations on startup

---

## Phase 5: User Story 3 — Async Database Session and Startup (Priority: P1)

**Goal**: Migrations run on backend startup (before serving); then seed runs; if migrations fail, process exits; injectable session available.

**Independent Test**: Start backend with DB up: migrations and seed run, then app serves; start with DB down or bad migration: process exits with non-zero code.

- [x] T027 [US3] In backend/app/main.py lifespan: before yield, run Alembic upgrade head programmatically (or subprocess); on failure exit process with non-zero code; then call init_db (implement stub in T030 if needed)
- [x] T028 [US3] Ensure get_session from backend/app/db/session.py is usable as FastAPI Depends() so routers/services can inject AsyncSession

**Checkpoint**: Startup order is migrations → seed → serve; exit on migration failure

---

## Phase 6: User Story 6 — Readiness Reflects Database (Priority: P1)

**Goal**: GET /ready returns 200 when DB is reachable and 503 Service Unavailable when not.

**Independent Test**: curl GET /ready with DB up → 200; with DB down or unreachable → 503.

- [x] T029 [US6] Update backend/app/api/health.py: GET /ready performs a real DB check (e.g. async session execute simple SELECT 1 or connection check); return 200 with body e.g. {"status":"ready"} when OK; return 503 with appropriate body when DB unreachable

**Checkpoint**: Readiness endpoint reflects real DB connectivity

---

## Phase 7: User Story 5 — Idempotent Seed (Priority: P2)

**Goal**: init_db creates one bootstrap tenant, one System Admin role, one System Admin user (mapped via group), and minimal MODULE_PERMISSIONS; safe to run on every startup; no duplicate inserts.

**Independent Test**: Run backend twice against same DB; no duplicate key errors; one bootstrap tenant, one System Admin role, one user linked via tenant_users and user_group_users, one group with group_roles to that role, and MODULE_PERMISSIONS rows (TENANT_*, USER_*, GROUP_*, ROLE_* per FRD).

- [x] T030 Implement backend/app/db/init_db.py: idempotent seed that creates (get-or-create by unique key) bootstrap tenant (e.g. tenant_code SYSTEM), one System Admin role (is_system_role=True) for that tenant, one User Group (e.g. System Admins), one System Admin user (is_system_user=True) with tenant_users and user_group_users and group_roles linking user→tenant, user→group, group→role; seed minimal MODULE_PERMISSIONS (TENANT_VIEW/CREATE/UPDATE/STATUS, USER_VIEW/CREATE/UPDATE/STATUS, GROUP_VIEW/CREATE/UPDATE/STATUS, ROLE_VIEW/CREATE/UPDATE/STATUS per data-model.md seed section); use async session from session.py; no duplicate inserts (check existence before insert or use upsert pattern)

**Checkpoint**: Seed runs on every startup; baseline data present; idempotent

---

## Phase 8: User Story 4 — Repository Layer (Priority: P2)

**Goal**: Repositories for Tenant, User, UserGroup, Role, ModulePermission and all four mapping tables; CRUD and queries only; use injectable session; no business logic.

**Independent Test**: Call each repository create/get/update/delete (or list) via session; confirm no permission or validation logic in repos.

- [x] T031 [P] [US4] Implement TenantRepository in backend/app/db/repositories/tenant.py with create, get_by_id, get_by_tenant_code, list (optional filter), update, delete; accept AsyncSession as dependency
- [x] T032 [P] [US4] Implement UserRepository in backend/app/db/repositories/user.py with create, get_by_id, get_by_email, list, update, delete; accept AsyncSession
- [x] T033 [P] [US4] Implement UserGroupRepository in backend/app/db/repositories/user_group.py with create, get_by_id, list_by_tenant, update, delete; accept AsyncSession
- [x] T034 [P] [US4] Implement RoleRepository in backend/app/db/repositories/role.py with create, get_by_id, list_by_tenant, update, delete; accept AsyncSession
- [x] T035 [P] [US4] Implement ModulePermissionRepository in backend/app/db/repositories/module_permission.py with create, get_by_id, get_by_permission_key, list, update, delete; accept AsyncSession
- [x] T036 [P] [US4] Implement TenantUserRepository in backend/app/db/repositories/tenant_user.py with create, get_by_id, get_by_tenant_and_user, list_by_tenant, list_by_user, update, delete; accept AsyncSession
- [x] T037 [P] [US4] Implement UserGroupUserRepository in backend/app/db/repositories/user_group_user.py with create, get_by_id, list_by_user_group, list_by_user, update, delete; accept AsyncSession
- [x] T038 [P] [US4] Implement GroupRoleRepository in backend/app/db/repositories/group_role.py with create, get_by_id, list_by_user_group, list_by_role, update, delete; accept AsyncSession
- [x] T039 [P] [US4] Implement RoleModulePermissionRepository in backend/app/db/repositories/role_module_permission.py with create, get_by_id, list_by_role, list_by_permission, update, delete; accept AsyncSession
- [x] T040 [US4] Update backend/app/db/repositories/__init__.py to export all repository classes

**Checkpoint**: All repositories available; services in later phases can use them

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Docs, env example, and validation

- [x] T041 [P] Ensure .env.example includes DATABASE_URL with placeholder postgresql+asyncpg://user:pass@host:5432/dbname and any backend env vars used by session or config
- [x] T042 Add backend/tests/db/ and backend/tests/db/repositories/ with __init__.py; add at least one async test that uses get_session and a repository (e.g. TenantRepository create and get_by_id) against test DB or fixture per constitution IX
- [x] T043 Add or update backend test for GET /ready: when DB available returns 200; when DB unavailable returns 503 (use fixture or mock)
- [x] T044 Run quickstart.md steps: start stack, verify migrations and seed, curl /ready 200 then 503 when DB down, alembic downgrade/upgrade

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately
- **Phase 2 (Foundation)**: Depends on Phase 1 — BLOCKS all user stories
- **Phase 3 (US2)**: Depends on Phase 2 — models and enums must exist before migrations
- **Phase 4 (US1)**: Depends on Phase 3 — Alembic needs metadata from models
- **Phase 5 (US3)**: Depends on Phase 4 and Phase 7 — lifespan runs migrations then init_db; implement init_db (Phase 7) before or with T027
- **Phase 6 (US6)**: Depends on Phase 2 (session) — can be done after Phase 2 or in parallel with 3–4 once session exists
- **Phase 7 (US5)**: Depends on Phase 2 and Phase 3 (session + models) — init_db uses session and model types
- **Phase 8 (US4)**: Depends on Phase 2 and Phase 3 (session + models) — repositories use session and models
- **Phase 9 (Polish)**: Depends on Phases 1–8 complete

**Recommended execution order**: 1 → 2 → 3 → 4 → 6 (US6 ready) → 7 (US5 init_db) → 5 (US3 lifespan, so migrations + seed run on startup) → 8 (US4 repos) → 9 (Polish). This way T027 calls the real init_db.

### User Story Completion Order

- **US2 (Domain model)**: Complete in Phase 3 first so US1 migrations have metadata
- **US1 (Schema)**: Phase 4 after US2
- **US3 (Startup)**: Phase 5 after US1; requires init_db (US5) implemented for full flow
- **US6 (Readiness)**: Phase 6; can run after Phase 2 (needs session for DB check)
- **US5 (Seed)**: Phase 7; implement init_db body; called from US3 lifespan
- **US4 (Repositories)**: Phase 8 after models exist

### Within Each Phase

- Models (US2): enums first, then table models in any order [P], then __init__.py
- Migrations (US1): env.py then migration files in table order (tenants → users → … → audit_log)
- Repositories (US4): all repos can be implemented in parallel [P] then __init__.py

### Parallel Opportunities

- Phase 1: T002 and T003 can run in parallel with T001 after T001
- Phase 3: T006–T016 are all [P] (different model files); T017 after
- Phase 4: T020–T026 are sequential per migration order (each migration depends on previous tables)
- Phase 8: T031–T039 are [P]; T040 after
- Phase 9: T041 [P] with T042–T044

---

## Parallel Example: User Story 2 (Models)

```text
# All model files in parallel:
T006 enums.py
T007 tenant.py
T008 user.py
T009 user_group.py
T010 role.py
T011 module_permission.py
T012 tenant_user.py
T013 user_group_user.py
T014 group_role.py
T015 role_module_permission.py
T016 audit_log.py
# Then T017 models/__init__.py
```

## Parallel Example: User Story 4 (Repositories)

```text
# All repository files in parallel:
T031 tenant.py
T032 user.py
T033 user_group.py
T034 role.py
T035 module_permission.py
T036 tenant_user.py
T037 user_group_user.py
T038 group_role.py
T039 role_module_permission.py
# Then T040 __init__.py
```

---

## Implementation Strategy

### MVP First (User Story 1 + 2 + 3 + 6)

1. Complete Phase 1: Setup  
2. Complete Phase 2: Foundation (config + session)  
3. Complete Phase 3: US2 (all models + enums)  
4. Complete Phase 4: US1 (Alembic + migrations)  
5. Complete Phase 5: US3 (lifespan: migrations then seed; init_db can be stub that no-ops until Phase 7)  
6. Complete Phase 6: US6 (GET /ready DB check)  
7. **Validate**: Start backend, run migrations, call /ready 200 and 503  
8. Then add Phase 7 (seed) and Phase 8 (repositories) and Phase 9 (polish)

### Incremental Delivery

1. Setup + Foundation → session and config ready  
2. US2 + US1 → schema and models in code and DB  
3. US3 + US6 → startup and readiness production-ready  
4. US5 → seed fills baseline data  
5. US4 → repositories for Phase 4 APIs  
6. Polish → tests and quickstart validation  

### Parallel Team Strategy

- After Foundation: one developer on US2 models, then US1 migrations  
- Another on US6 ready endpoint (after session exists) and US3 lifespan  
- After US2/US1: one on US5 init_db, one on US4 repositories  
- Polish: env docs, tests, quickstart run  

---

## Notes

- [P] = different files, no shared mutable state
- [USn] = task belongs to that user story for traceability
- Migrations: use data-model.md and ref_docs/Logical_Data_Model.md for exact columns and indexes; case-insensitive UQ via LOWER() in migration; partial unique on users.okta_user_id WHERE okta_user_id IS NOT NULL
- init_db: use get-or-create by tenant_code, role_name, permission_key, email (or similar) to avoid duplicate inserts on concurrent or repeated run
- Commit after each task or logical group; stop at any checkpoint to validate that story independently
