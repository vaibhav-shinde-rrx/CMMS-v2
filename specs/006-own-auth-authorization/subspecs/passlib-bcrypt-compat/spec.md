# Sub-Spec: Passlib and Bcrypt Compatibility for Docker Startup

**Parent spec**: [006-own-auth-authorization](../../spec.md)  
**Created**: 2026-03-08  
**Status**: Draft  
**Input**: Fix the failure observed when running `docker compose up --build`: during application startup, seeding fails while hashing the System Admin password. The failure is caused by compatibility issues between the password-hashing library and the underlying bcrypt implementation (e.g. version detection and a 72-byte password limit during internal checks). The system uses a central security module for hashing and verification; hashing occurs during user creation, password change, and seed creation of the System Admin user. Users are never self-registered: System Admin is created at bootstrap, creates Tenants and the first Tenant Admin; Tenant Admin manages users, groups, roles, and permissions; employees log in with credentials created by Tenant Admin.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Docker Stack Starts and Seed Completes (Priority: P1)

As a developer or operator, I run `docker compose up --build` so that the backend service starts successfully and application startup completes, including running database migrations and the bootstrap seed. The seed must create the System Admin user with a stored password credential (hashed) so that the system is usable for first login without manual database edits.

**Why this priority**: If startup fails, the stack is unusable in Docker; seed is the only way the System Admin account is created, so fixing startup unblocks all Docker-based workflows.

**Independent Test**: Run `docker compose up --build`; the backend container must reach a "started" or "listening" state without application startup errors. A subsequent login request with the seeded System Admin credentials must succeed (valid credentials accepted).

**Acceptance Scenarios**:

1. **Given** a clean environment (or fresh DB), **When** I run `docker compose up --build`, **Then** the backend service starts and application startup (including seed) completes without errors; no traceback or "Application startup failed" in logs.
2. **Given** the backend has started successfully after seed, **When** I attempt to sign in with the seeded System Admin email and password, **Then** the system accepts the credentials and returns a valid session (e.g. tokens or success response).
3. **Given** the same dependency and runtime setup (e.g. Python 3.12 in Docker), **When** any code path calls the central "hash password" function (e.g. at seed, user creation, or password change), **Then** the operation completes successfully and does not raise due to library or runtime compatibility (e.g. version detection or input length limits).

---

### User Story 2 - Password Hashing Reliable Across Environments (Priority: P1)

As the system, I need password hashing and verification to work consistently in all environments (local development, Docker, CI) so that user creation, password change, and seed all succeed regardless of where the application runs. Passwords must be hashed and stored without errors; verification against stored hashes must work for login and change-password flows.

**Why this priority**: Incompatibility in one environment (e.g. Docker) breaks deployment and onboarding; hashing is required for security and for the provisioning model (no self-registration).

**Independent Test**: In the same runtime used by Docker (e.g. Python 3.12), run the test suite or a minimal script that (1) hashes a password, (2) verifies it against the hash, (3) runs seed (or equivalent) that hashes the System Admin password. All steps must complete without exceptions.

**Acceptance Scenarios**:

1. **Given** the central security module that provides hash and verify, **When** the module is used to hash a plaintext password (within the allowed complexity and length policy), **Then** the operation succeeds and returns a stored representation that can later be used for verification.
2. **Given** a stored password hash created by the system, **When** the module is used to verify a matching plaintext password, **Then** verification succeeds; when the plaintext does not match, verification fails.
3. **Given** the bootstrap seed that creates the System Admin user, **When** seed runs at application startup, **Then** the System Admin user is created with a valid stored password hash (no exception, no truncation or compatibility error); the same hash is verifiable for login.

---

### Edge Cases

- Passwords at the maximum allowed length (e.g. 72 bytes or the policy limit): hashing must either succeed or fail with a clear, documented validation error (e.g. "password too long"); the system must not fail with an opaque library error during internal checks.
- Different Python or runtime versions (e.g. 3.12 in Docker vs 3.11 locally): dependency choices must result in compatible behavior in all supported runtimes so that seed and hashing work in each.
- Existing databases that already have a System Admin user with a stored hash: seed must remain idempotent; if the fix changes how hashes are produced, verification of existing hashes must still work (backward compatibility) or migration path is documented.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Application startup (including database seed) MUST complete successfully when the backend is run in the Docker environment produced by `docker compose up --build`, so that the backend service reaches a ready state and no "Application startup failed" or traceback is logged due to password hashing.
- **FR-002**: The bootstrap seed MUST create or update the System Admin user with a stored password credential (hashed) that can be used for first login, without manual database or credential injection.
- **FR-003**: The central security module that performs password hashing and verification MUST operate successfully in all supported runtimes (e.g. local and Docker) for: (a) hashing a password at seed, (b) hashing at user creation, (c) hashing at password change, (d) verification at login and at change-password.
- **FR-004**: Dependency versions for the password-hashing stack MUST be chosen and pinned so that no compatibility errors (e.g. version detection failures or input-length limits during internal library checks) occur when hashing or verifying in the supported Python and Docker environment.
- **FR-005**: Passwords supplied to the hashing function MUST be constrained or handled so that any internal library limit (e.g. 72-byte effective limit) is not exceeded by normal use (seed, user creation, change-password); the system MUST NOT fail with an opaque "password cannot be longer than N bytes" error during seed or user-facing flows when the password meets the stated policy.

### Key Entities

- **System Admin (seed user)**: Created during system bootstrap; has a stored password hash; used for first login and for creating Tenants and the first Tenant Admin. No self-registration; this user is the entry point for the provisioning model.
- **Central security module**: Provides hash and verify operations used by seed, user creation, and password change. Must behave consistently across environments.
- **User provisioning model**: System Level (System Admin at bootstrap) → Tenant creation → Tenant Admin → Tenant Administration (users, groups, roles, permissions) → User Level (employees log in with admin-created credentials). No self-registration.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Running `docker compose up --build` results in the backend service starting successfully; application startup and seed complete without errors (no traceback or "Application startup failed" in logs).
- **SC-002**: After a successful Docker startup, signing in with the seeded System Admin credentials returns success (e.g. 200 and tokens); no credential or hashing error.
- **SC-003**: In the same runtime as Docker (e.g. Python 3.12), all code paths that hash or verify passwords (seed, user creation, password change, login) complete without compatibility-related exceptions.
- **SC-004**: No regressions: existing behavior for login, change-password, and user creation (where implemented) continues to work in environments where it currently succeeds; verification of existing stored hashes remains valid.

## Assumptions

- The project continues to use a single, central security module for password hash and verify; the fix will align dependency versions and any input handling with that module rather than replacing the hashing algorithm or module.
- The supported environment includes Python 3.12 (e.g. in Docker); dependency pins must be compatible with this runtime.
- The seed remains idempotent and is the only mechanism that creates the System Admin user with a known default password for initial access; there is no out-of-band credential setup.
- User provisioning model is as stated: no self-registration; System Admin → Tenants → Tenant Admin → users/groups/roles/permissions → employee login.

## Dependencies

- Parent spec 006-own-auth-authorization (auth and seed design).
- Existing backend application startup and seed logic (main lifespan, init_db seed).
- Docker and Compose setup used for `docker compose up --build`.
