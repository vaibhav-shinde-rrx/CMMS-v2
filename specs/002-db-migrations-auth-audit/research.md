# Research: 002-db-migrations-auth-audit

**Feature**: CMMS User Management — Data Layer  
**Date**: 2026-03-06

## 1. Alembic with async SQLAlchemy and SQLModel

**Decision**: Use Alembic with an async-capable `env.py` that uses the same metadata as the application’s SQLModel tables. Run migrations in synchronous mode from the CLI (Alembic’s `run_async` or a sync wrapper around the async engine) so that `alembic upgrade head` and `downgrade` work in the container and CI. The application uses AsyncEngine/AsyncSession at runtime; migrations may use a sync wrapper (e.g. `run_sync` on the engine) so that autogenerate and upgrade/downgrade see the same schema.

**Rationale**: Constitution requires Alembic and a single source of metadata. Async engines can be run synchronously for migration execution; autogenerate reads MetaData from `backend/app/models/` so migrations stay in sync with code.

**Alternatives considered**: Purely sync Alembic with a separate sync engine — rejected because we keep one engine config (async) and one models package. Generating migrations by running a sync script that imports models and runs `alembic revision --autogenerate` is the standard approach.

---

## 2. SQLModel table models and UUID primary keys

**Decision**: Define every table as `class X(SQLModel, table=True)` with explicit `Field(primary_key=True)` or default primary key for UUID columns. Use `uuid.uuid4()` for new IDs in application code; in migrations use `sa.UUID()` or equivalent. SQLModel’s `UUID` type (or SQLAlchemy’s `Uuid`) for PK and FK columns. Export all models from `models/__init__.py` so Alembic can import `metadata` from a single place.

**Rationale**: Constitution (Principle X) requires SQLModel only; no raw `Column()` or `mapped_column()`. LDM specifies UUID PKs; Python’s `uuid.UUID` and SQLAlchemy’s Uuid are well supported.

**Alternatives considered**: Integer PKs — rejected; LDM and FRD specify UUIDs. Using only SQLAlchemy DeclarativeBase — rejected; constitution mandates SQLModel.

---

## 3. Case-insensitive uniqueness for TenantName and TenantCode

**Decision**: In migrations, create unique indexes on `LOWER(tenant_name)` and `LOWER(tenant_code)` (PostgreSQL: `sqlalchemy.func.lower(tenants.c.tenant_name)`). Application and DB then enforce case-insensitive uniqueness. Do not rely on application-level lowercasing alone for uniqueness.

**Rationale**: Spec and LDM require case-insensitive uniqueness for tenant name/code. Database enforcement avoids races and keeps a single source of truth.

**Alternatives considered**: Case-sensitive unique constraints only — rejected per spec. Application-only checks — rejected for race conditions.

---

## 4. Partial unique index on users.okta_user_id

**Decision**: In the migration that creates `users`, add a unique index with `WHERE okta_user_id IS NOT NULL` (PostgreSQL: `UniqueConstraint('okta_user_id', postgresql_where=sa.text('okta_user_id IS NOT NULL'))` or equivalent in Alembic). This allows multiple NULLs while enforcing uniqueness when Okta ID is set.

**Rationale**: LDM explicitly specifies this pattern to avoid false conflicts on NULL and support future Okta integration.

**Alternatives considered**: Unconditional unique on `okta_user_id` — rejected because multiple users can have NULL (e.g. local-only users). No unique — rejected; LDM requires uniqueness when populated.

---

## 5. Injectable async session (dependency)

**Decision**: Provide a single `get_session()` async generator (or similar) in `backend/app/db/session.py` that yields an `AsyncSession` and is used as a FastAPI dependency. Repositories accept the session as an argument (injected by the router or service layer in later phases). No global session; session lifecycle tied to request or explicit scope.

**Rationale**: Constitution requires centralized session in `session.py` and async-only DB access. Dependency injection keeps tests and boundaries clear.

**Alternatives considered**: Global session per request — rejected in favor of explicit injection. Sync session — rejected; constitution requires async.

---

## 6. Startup order: migrations → seed → serve; exit on migration failure

**Decision**: In FastAPI lifespan (or prestart/entrypoint): (1) Create async engine and run migrations (e.g. run Alembic upgrade head programmatically or via subprocess); (2) if migrations fail, exit process with non-zero code; (3) run init_db (seed); (4) start serving. Seed is idempotent so multiple runs are safe.

**Rationale**: Spec requires migrations on startup, exit on migration failure, and seed on every startup. Lifespan or a dedicated startup script can orchestrate this; no serving until schema is ready.

**Alternatives considered**: Migrations in Docker entrypoint only — acceptable if entrypoint runs migrations then starts the app. Starting the app and reporting not ready when migrations fail — rejected per spec (must exit).

---

## 7. Idempotent seed (init_db) and bootstrap tenant

**Decision**: Seed creates: (1) one bootstrap tenant (required for tenant-scoped role/group); (2) one System Admin role (IsSystemRole=True) for that tenant; (3) one User Group (e.g. "System Admins"); (4) one System Admin user (IsSystemUser=True), linked to the bootstrap tenant via TENANT_USERS and to the group via USER_GROUP_USERS; (5) GROUP_ROLES linking that group to the System Admin role; (6) minimal MODULE_PERMISSIONS rows (TENANT_VIEW/CREATE/UPDATE/STATUS, USER_*, GROUP_*, ROLE_* per FRD). Use “get or create” by unique key (e.g. tenant code, role name, permission key) to avoid duplicate inserts. Optional: assign all seeded permissions to the System Admin role (ROLE_MODULE_PERMISSIONS) in this phase or defer to Phase 3.

**Rationale**: Spec requires one System Admin role + one user mapped through a group; LDM has roles tenant-scoped so a bootstrap tenant is needed. FRD permission keys define the minimal set. Idempotency via unique lookups or upsert.

**Alternatives considered**: No bootstrap tenant — rejected; roles require TenantId. Seed only roles/users without permissions — rejected; spec requires minimal MODULE_PERMISSIONS for role–permission assignment.

---

## 8. ActionType and EntityName enum values (audit)

**Decision**: Define Python enums matching the LDM and FRD. ActionType: tenant (TENANT_CREATED, TENANT_UPDATED, TENANT_ACTIVATED, TENANT_DEACTIVATED), user (USER_CREATED, USER_UPDATED, USER_ACTIVATED, USER_DEACTIVATED, USER_LOGIN, USER_LOGOUT), user_group (USER_GROUP_CREATED, USER_GROUP_UPDATED, USER_GROUP_ACTIVATED, USER_GROUP_DEACTIVATED), membership (MEMBER_ADDED, MEMBER_REMOVED), role (ROLE_CREATED, ROLE_UPDATED, ROLE_ACTIVATED, ROLE_DEACTIVATED), role permission (PERMISSION_ASSIGNED, PERMISSION_REVOKED), permission (PERMISSION_CREATED, PERMISSION_ACTIVATED, PERMISSION_DEACTIVATED, PERMISSION_UPDATED). EntityName: TENANT, USER, USER_GROUP, ROLE, MODULE_PERMISSION, ROLE_MODULE_PERMISSION. Store as string in DB (VARCHAR); model uses enums; documentation states OldValue/NewValue must never contain PasswordHash or other credentials.

**Rationale**: LDM and FRD list the events and entity names; enums keep application and audit consistent. String storage preserves compatibility and readability in DB.

**Alternatives considered**: Integer enums — rejected; LDM says “stored as string enum”. Free-form strings — rejected; enums reduce errors.

---

## 9. PasswordHash and PasswordSalt nullable on User

**Decision**: In the User model and migration, make PasswordHash and PasswordSalt nullable (no NOT NULL). This supports internal JWT (password set) and future Okta-only users (no local password). Application logic in Phase 3 will enforce “password required for local auth” when AuthProvider is LOCAL.

**Rationale**: Spec and clarifications require nullable password storage for flexibility; LDM shows NOT NULL but spec overrides for this feature.

**Alternatives considered**: Keeping NOT NULL — rejected per spec. Separate table for local credentials — rejected; single User table with nullable password is simpler.
