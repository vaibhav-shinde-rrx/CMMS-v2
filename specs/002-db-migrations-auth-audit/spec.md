# Feature Specification: CMMS User Management — Data Layer (Schema, ORM, Repositories, Seed)

**Feature Branch**: `002-db-migrations-auth-audit`  
**Created**: 2026-03-06  
**Status**: Draft  
**Input**: Data layer for the CMMS User Management module: database schema, ORM, repositories, and idempotent seed only. No login API or business APIs. Phase 1 (scaffold, Docker, health) done. Table definitions, column types, indexes, AUDIT_LOG, and ActionType/EntityName per Logical Data Model (LDM) and FRD.

## Clarifications

### Session 2026-03-06

- Q: When the database is unreachable, what should the readiness endpoint return? → A: 503 Service Unavailable (dependency unavailable; orchestrators treat as temporary).
- Q: What default roles and users should seed create? → A: One System Admin role + one System Admin user, mapped through a group. No other roles at seed time—Tenant Admins and Standard Users are created through the application flow, not seeding.
- Q: Should init_db/seed run on every backend startup or only when explicitly invoked? → A: Run seed automatically on every backend startup (after migrations).
- Q: If migrations fail on startup (e.g. DB down or migration error), should the backend exit or start and report not ready? → A: Exit (fail to start) if migrations fail—process does not serve traffic until schema is applied.
- Q: Should seed create any MODULE_PERMISSIONS rows? → A: Seed a minimal set of MODULE_PERMISSIONS (e.g. core User Management permission keys per FRD/LDM) so role–permission assignment has something to attach to.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Versioned, Reversible Schema (Priority: P1)

As an operator or developer, I can apply and roll back database schema changes in a repeatable, ordered way so that environments stay in sync and changes are auditable.

**Why this priority**: Without a versioned schema, the persistence layer cannot be evolved safely across environments.

**Independent Test**: Run schema apply and rollback against a database; confirm tables, indexes, and foreign keys match the LDM and that reverting leaves no broken state.

**Acceptance Scenarios**:

1. **Given** a database with no User Management tables, **When** schema migrations are applied in order, **Then** all core, tenant-level, mapping, and audit tables exist with correct primary keys, unique constraints (including case-insensitive uniqueness for tenant name/code per LDM), partial unique index on user Okta identifier where present, and all foreign keys and indexes as defined in the LDM.
2. **Given** migrations have been applied, **When** the latest migration is rolled back, **Then** the database returns to the previous schema state without breaking existing columns or leaving orphaned objects.
3. **Given** an existing schema with no prior User Management tables, **When** migrations run, **Then** no existing columns are altered in a breaking way.

---

### User Story 2 - Domain Model and Audit Enums (Priority: P1)

As a developer, I have a single place that defines every entity and every audit action/entity type so that application code and audit logging stay consistent with the data model.

**Why this priority**: ORM and enums are the bridge between the database and future services; they must exist before APIs or audit writes.

**Independent Test**: Load the domain models and enums; confirm they align with the LDM (tables, relationships) and with the documented ActionType and EntityName values; confirm audit payloads are documented to never include sensitive fields (e.g. password hash).

**Acceptance Scenarios**:

1. **Given** the persistence layer, **When** I inspect the entity definitions, **Then** every LDM table (tenants, users, user groups, roles, module permissions, tenant-users, user-group-users, group-roles, role-module-permissions, audit_log) is represented with correct attributes and relationships.
2. **Given** audit support, **When** I inspect the action and entity type enums, **Then** they cover tenant, user, user group, role, module permission, and role-module-permission events (create, update, activate, deactivate, member add/remove, permission assign/revoke, etc.) and entity names (tenant, user, user_group, role, module_permission, role_module_permission).
3. **Given** audit log design, **When** I read the documentation, **Then** it is explicit that OldValue/NewValue must never contain password hash or other sensitive credentials.

---

### User Story 3 - Async Database Session and Startup (Priority: P1)

As a developer, I use an async database session that is injectable so that services and repositories can run queries without managing connection lifecycle, and the application runs migrations on startup so the database is ready before handling requests.

**Why this priority**: Async session and startup migrations are prerequisites for repositories and for a correct readiness check.

**Independent Test**: Start the backend; confirm migrations run (e.g. via prestart or entrypoint) and that a dependency-injectable session is available for database access.

**Acceptance Scenarios**:

1. **Given** the backend process, **When** it starts, **Then** schema migrations run (e.g. prestart or entrypoint), then idempotent seed runs, so the database schema and baseline data (System Admin role and user) are in place before the API serves traffic.
2. **Given** the application, **When** a component requests a database session, **Then** it receives an async session that can execute queries and is managed by the application (injectable dependency).
3. **Given** the migration tooling, **When** configured for the project, **Then** it is wired to the same entity definitions used by the application so schema and code stay aligned.

---

### User Story 4 - Repository Layer (Priority: P2)

As a developer, I can perform create, read, update, and delete (and simple queries) for tenants, users, user groups, roles, and module permissions (and their mappings) through a repository layer that uses the injectable session and contains no business logic.

**Why this priority**: Repositories isolate data access so that future phases can implement business rules and APIs on top of them.

**Independent Test**: Call repository methods for each entity (and mappings as needed); confirm data is read and written correctly and that no business rules (e.g. permission checks, validation beyond persistence) live in the repository layer.

**Acceptance Scenarios**:

1. **Given** a tenant, user, user group, role, or module permission (or a mapping row), **When** I use the corresponding repository, **Then** I can create, read, update, and delete (or query) using the injectable session only.
2. **Given** any repository, **When** I inspect its behavior, **Then** it contains no business logic—only CRUD and queries; services will enforce rules in a later phase.
3. **Given** mapping tables (tenant-users, user-group-users, group-roles, role-module-permissions), **When** I need to read or write them, **Then** repositories expose the necessary operations (either dedicated mapping repos or methods on related entity repos).

---

### User Story 5 - Idempotent Seed (Priority: P2)

As an operator or developer, I can rely on the backend to run an idempotent seed automatically on every startup (after migrations), creating one System Admin role, one System Admin user (mapped through a group), and a minimal set of MODULE_PERMISSIONS (e.g. core User Management keys per FRD/LDM), so that a new environment or reset database has a known baseline and role–permission assignment has something to attach to, without duplicate inserts. Tenant Admin and Standard User roles are created through the application flow, not seeding.

**Why this priority**: Seed data enables consistent onboarding of new environments and local development with a single bootstrap identity.

**Independent Test**: Run the init/seed step multiple times against the same database; confirm no duplicate key errors and that one System Admin role, one System Admin user (mapped through a group), and a minimal set of MODULE_PERMISSIONS are present.

**Acceptance Scenarios**:

1. **Given** an empty or already-seeded database, **When** the idempotent init/seed runs, **Then** one System Admin role, one System Admin user (mapped to that role through a group), and a minimal set of MODULE_PERMISSIONS (core User Management keys per FRD/LDM) exist, and no duplicate-insert errors occur.
2. **Given** any run of the init/seed, **When** it completes, **Then** it is safe to run again on every startup or via a script without side effects beyond ensuring baseline data.
3. **Given** the seeded data, **When** I inspect roles and users, **Then** no Tenant Admin or Standard User roles are created by seed; those are created through the application flow in later phases.

---

### User Story 6 - Readiness Reflects Database (Priority: P1)

As an operator or a load balancer, the readiness endpoint (e.g. GET /ready) reflects real database connectivity so that the service is only considered ready when it can reach the database.

**Why this priority**: Phase 1 may have stubbed readiness; this phase makes readiness meaningful for deployment and orchestration.

**Independent Test**: Call GET /ready with the database up and with the database down or unreachable; confirm success when connected and failure when not.

**Acceptance Scenarios**:

1. **Given** the database is reachable, **When** I call the readiness endpoint, **Then** it returns a successful response (e.g. 200) indicating the service is ready to accept traffic.
2. **Given** the database is unreachable or down, **When** I call the readiness endpoint, **Then** it returns 503 Service Unavailable so that orchestrators do not send traffic to the instance.

---

### Edge Cases

- What happens when migrations fail on startup (e.g. database down or migration error)? The backend must exit and not serve traffic until migrations succeed; it must not start and report not ready.
- What happens when migrations are run out of order? Migration tooling must enforce ordering so that dependencies (e.g. tenants before users) are always applied in the correct sequence.
- What happens when the same tenant name or code (case-insensitive) already exists? The schema must enforce uniqueness (per LDM) so that duplicate inserts fail at the database level; application logic in a later phase will return appropriate conflict responses.
- What happens when a user has no password (e.g. Okta-only)? The user entity must support nullable password storage where required (e.g. for external identity) while supporting internal JWT auth when password is present.
- What happens when init_db is run concurrently? Design must avoid duplicate inserts (e.g. upsert or check-then-insert) so that concurrent runs do not cause constraint violations.

## Requirements *(mandatory)*

### Functional Requirements

**Schema (versioned, reversible)**

- **FR-001**: The system MUST provide a versioned database schema that creates, in order: TENANTS (with case-insensitive unique constraints on name and code per LDM); USERS (with UserId, Email, optional PasswordHash for internal JWT, OktaUserId with partial unique index where not null, FirstName, LastName, IsActive, IsSystemUser, and audit/lockout fields per LDM); USER_GROUPS; ROLES; MODULE_PERMISSIONS; mapping tables TENANT_USERS, USER_GROUP_USERS, GROUP_ROLES, ROLE_MODULE_PERMISSIONS; and AUDIT_LOG (AuditLogId, ActionType, EntityName, EntityId, OldValue/NewValue as JSONB, ChangedAt, ChangedBy, TenantId nullable), with all indexes and foreign keys per LDM.
- **FR-002**: Schema changes MUST be reversible (rollback supported) and MUST NOT introduce breaking changes to existing columns if any already exist.

**Domain model and audit enums**

- **FR-003**: The system MUST expose a domain model for every table above (tenants, users, user groups, roles, module permissions, mapping tables, audit log) with attributes and relationships aligned to the LDM.
- **FR-004**: The system MUST provide enumerated values for ActionType and EntityName per LDM (e.g. tenant created/updated/activated/deactivated; user created/profile updated/activated/deactivated; user group and role lifecycle; membership and permission assign/revoke; entity names tenant, user, user_group, role, module_permission, role_module_permission). The audit log model MUST use these enums.
- **FR-005**: Documentation MUST state that OldValue and NewValue in the audit log must never contain PasswordHash or other sensitive credentials.

**Async database and session**

- **FR-006**: The system MUST use an async database engine and provide an injectable async session for data access.
- **FR-007**: The migration tooling MUST be configured for async and MUST be wired to the same entity definitions as the application. Migrations MUST run on backend startup (e.g. prestart or entrypoint). If migrations fail (e.g. database unreachable or migration error), the backend MUST exit and MUST NOT serve traffic until the schema is successfully applied.

**Repository layer**

- **FR-008**: The system MUST provide a repository layer for Tenant, User, UserGroup, Role, and ModulePermission (and for mapping tables as needed). Repositories MUST use the injectable session and MUST contain only CRUD and queries—no business logic. Services will use repositories in later phases.

**Seed**

- **FR-009**: The system MUST provide an idempotent init_db (or equivalent) that creates one System Admin role, one System Admin user (mapped to that role through a group), and a minimal set of MODULE_PERMISSIONS (e.g. core User Management permission keys per FRD/LDM). No other roles (e.g. Tenant Admin, Standard User) are created at seed time—those are created through the application flow. Seed MUST run automatically on every backend startup (after migrations) and MUST be safe to run repeatedly (no duplicate inserts).

**Readiness**

- **FR-010**: The readiness endpoint (e.g. GET /ready) MUST reflect actual database connectivity (e.g. a simple query or connection check). It MUST return success (e.g. 200) when the database is reachable and 503 Service Unavailable when it is not.

### Key Entities

- **Tenant**: Organizational boundary; attributes include tenant name (unique, case-insensitive), tenant code (unique, case-insensitive), description, subscription plan, timezone, primary and optional secondary contact info, IsActive, and audit timestamps and actors per LDM.
- **User**: Identity record; attributes include Email (unique), optional PasswordHash (for internal JWT), optional OktaUserId (unique when present via partial index), FirstName, LastName, IsActive, IsSystemUser, and audit/lockout fields (FailedLoginAttempts, IsLocked, LockoutUntil, etc.) per LDM.
- **UserGroup**: Tenant-scoped group; GroupName unique per tenant; links to Tenant and audit fields per LDM.
- **Role**: Tenant-scoped role; RoleName unique per tenant; system and active flags; audit fields per LDM.
- **ModulePermission**: Permission master; ModuleName, PermissionName, PermissionKey (unique); audit fields per LDM.
- **Mapping entities**: TenantUsers, UserGroupUsers, GroupRoles, RoleModulePermissions—each links two entities with IsActive and audit fields per LDM.
- **AuditLog**: Immutable log row with ActionType, EntityName, EntityId, OldValue/NewValue (JSONB), ChangedAt, ChangedBy, optional TenantId; ActionType and EntityName are enumerated per LDM; OldValue/NewValue must never contain PasswordHash.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All LDM tables (tenants, users, user groups, roles, module permissions, four mapping tables, audit_log) exist after running migrations; all primary keys, unique constraints (including case-insensitive tenant name/code and partial unique OktaUserId), indexes, and foreign keys match the LDM.
- **SC-002**: Rolling back the latest migration restores the previous schema state without breaking existing columns or leaving invalid references.
- **SC-002b**: If migrations fail on startup, the backend process exits and does not serve traffic until schema is successfully applied.
- **SC-003**: Every table has a corresponding domain model; ActionType and EntityName are represented as enums covering all LDM-defined events and entity names; audit documentation explicitly forbids storing password hash in OldValue/NewValue.
- **SC-004**: Backend startup runs migrations then seed before serving traffic; an injectable async session is available for database access; migration tooling uses the same entity definitions as the application.
- **SC-005**: Repositories exist for Tenant, User, UserGroup, Role, ModulePermission (and mappings as needed); they perform only CRUD and queries via the injectable session with no business logic.
- **SC-006**: Running init_db (or equivalent) one or more times creates one System Admin role, one System Admin user (mapped through a group), and a minimal set of MODULE_PERMISSIONS (core User Management keys per FRD/LDM), with no duplicate-insert errors; Tenant Admin and Standard User roles are not created by seed.
- **SC-007**: GET /ready returns success (e.g. 200) when the database is reachable and 503 Service Unavailable when it is not, so that readiness reflects real database connectivity.

## Out of Scope

- Login API, JWT issuance, or any authentication logic (Phase 3).
- Tenant, User, Group, Role, or Permission REST APIs (Phase 4).
- Writing audit log rows from the application (repositories and models are ready; audit write behavior is implemented in Phase 3–4).
- USER_PREFERENCES table (not in this data layer scope).

## Assumptions

- The Logical Data Model (LDM) and CMMS User Management FRD are the source of truth for table names, column types, constraints, indexes, and for ActionType/EntityName values; this spec defers to those documents for exact definitions.
- Phase 1 (foundation scaffold, Docker, health) is complete; the backend and frontend scaffold exist, and the readiness endpoint may currently be stubbed—this phase replaces that with a real DB check.
- Seed creates exactly one System Admin role, one System Admin user (mapped through a group), and a minimal set of MODULE_PERMISSIONS (core User Management keys per FRD/LDM); Tenant Admin and Standard User roles are created through the application flow, not seeding. Exact permission assignments for the System Admin role (which permissions to attach via ROLE_MODULE_PERMISSIONS) can be refined in a later phase.
- Case-insensitive uniqueness for tenant name and code is implemented at the database or migration layer (e.g. unique index on lower(name)), per LDM.
- PasswordHash is nullable on the User entity to support both internal JWT (password stored) and future external identity (e.g. Okta-only) scenarios.

## Dependencies

- Phase 1 (001-foundation-scaffold): backend and frontend scaffold, Docker, health endpoints, project structure.
- Reference documents: `ref_docs/Logical_Data_Model.md`, `ref_docs/CMMS_User_Management_FRD.md` for table definitions, column types, indexes, AUDIT_LOG structure, and ActionType/EntityName.
