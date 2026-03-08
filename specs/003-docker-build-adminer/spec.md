# Feature Specification: Docker Compose Build Fix and Database Admin UI

**Feature Branch**: `003-docker-build-adminer`  
**Created**: 2026-03-06  
**Status**: Draft  
**Input**: Fix Docker Compose frontend build failure (dependency lock sync) and add Adminer to the Docker stack so the full stack can be brought up with `docker compose up --build` and operators can manage the database via a web UI.

## Clarifications

### Session 2026-03-06

- Q: Should the database admin UI be reachable only from the host (localhost) or from any network? → A: Localhost only (127.0.0.1:port); not exposed on the network.
- Q: Should the spec require documenting or pinning the Node (and optionally npm) version used in the frontend Docker image? → A: Pin in Dockerfile (fixed Node and optionally npm version in the frontend Dockerfile).
- Q: Should the database admin UI be enabled by default when running Compose or opt-in (e.g. override/profile)? → A: Default on (defined in main Compose file and started with the rest of the services).
- Q: Should the spec explicitly state that only Adminer is in scope (other DB admin tools out of scope)? → A: Adminer only; other DB admin UIs (e.g. pgAdmin) are out of scope for this feature.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Full Stack Starts via Docker Compose (Priority: P1)

As a developer or operator, I run `docker compose up --build` so that the entire application stack (backend, frontend, database) builds and starts in one command. The frontend build must complete successfully; no dependency mismatch errors during the build.

**Why this priority**: Without a working Compose build, the team cannot validate or run the application in a containerized environment.

**Independent Test**: Run `docker compose build` (or `docker compose up --build`). All service images build successfully; the frontend build step completes without errors related to dependency manifests.

**Acceptance Scenarios**:

1. **Given** the repository with current dependency manifests, **When** I run `docker compose build`, **Then** all images build successfully and the frontend image is created.
2. **Given** a clean clone of the repository, **When** I run `docker compose up --build`, **Then** all services start and the frontend is reachable (or build completes without dependency errors).
3. **Given** the fixed lock file committed, **When** another developer or CI runs the same Compose build, **Then** the build succeeds without manual steps (reproducible install).

---

### User Story 2 - Database Admin UI Available in Stack (Priority: P2)

As an operator or developer, I want a database administration UI included in the Docker Compose stack so that I can inspect and manage the database (e.g., run queries, view tables) without installing extra tools locally.

**Why this priority**: Enables day-to-day inspection and debugging of the database as the data layer evolves.

**Independent Test**: Start the stack with Compose; open the admin UI in a browser; connect to the database using the same credentials as the backend and perform a read-only or minimal write operation (e.g., view a table).

**Acceptance Scenarios**:

1. **Given** the stack is running, **When** I open the database admin UI in a browser (at the documented URL/port), **Then** I can log in with the same database credentials used by the backend.
2. **Given** I am logged into the admin UI, **When** I navigate to the database used by the application, **Then** I can view schema and data (tables, rows) as permitted by the role.
3. **Given** the Compose file, **When** I run `docker compose up`, **Then** the database admin service starts with the rest of the stack and is reachable on a defined port.

---

### Edge Cases

- What happens when the lock file is regenerated with a different tool version than the one used in the Docker image? Build must remain reproducible (lock file and image tool version alignment).
- What happens when the database is not yet ready? Admin UI should handle connection failures gracefully (no crash; retry or clear error).
- What if Node or npm version in the image differs from local? Build and install steps must succeed in the container; document or pin versions if needed to avoid version drift.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The containerized frontend build MUST complete successfully when running the Compose build (e.g., `docker compose build` or `docker compose up --build`) without manual intervention beyond cloning and configuring environment.
- **FR-002**: The dependency lock file and the dependency manifest MUST be kept in sync so that a reproducible install (e.g., lockfile-based install) succeeds inside the frontend container during build.
- **FR-003**: After the fix, the frontend container MUST start successfully as part of the Compose stack and the frontend build step (e.g., dependency install and asset build) MUST complete without dependency mismatch or missing-package errors.
- **FR-004**: A database administration web UI service MUST be included in the main Compose file and MUST start by default with the rest of the services (i.e. not behind a profile or override).
- **FR-005**: The database admin UI MUST allow operators to connect to the same database instance used by the application, using the same credentials (or documented credentials) as the backend.
- **FR-006**: The database admin UI MUST be reachable on a defined port (or URL) when the stack is running, and the port (or host) MUST be documented (e.g., in quickstart or Compose comments). The service MUST bind to localhost only (e.g. 127.0.0.1:port) so that it is not accessible from other hosts on the network.
- **FR-007**: Fixing the build MUST NOT introduce new build or runtime failures (e.g., dependency conflicts, broken lint or type-check, or broken frontend runtime behavior).
- **FR-008**: The frontend Docker image MUST use a pinned Node (and optionally npm) version so that dependency install and build are reproducible and not subject to version drift between local and container.

### Key Entities

- **Dependency manifest**: Declares frontend dependencies; must have a corresponding lock file that matches so that installs are reproducible.
- **Lock file**: Canonical list of exact dependency versions; must stay in sync with the manifest and be committed so that CI and Docker use the same versions.
- **Database admin service**: A containerized web UI that connects to the application database; configured via Compose (image, port, environment).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `docker compose build` completes successfully for all services (including frontend) without dependency-related errors, on a clean clone with only environment configured.
- **SC-002**: The frontend container starts and serves (or builds) the application without dependency mismatch or missing-package errors.
- **SC-003**: Operators can open the database admin UI in a browser and connect to the application database within one minute of the stack being up.
- **SC-004**: No new regressions: existing health checks, lint, and type checks (or equivalent quality gates) still pass after the lock file and Compose changes.
- **SC-005**: The same Compose build and run steps work for any team member or CI pipeline that has the updated lock file and Compose configuration (reproducibility).

## Assumptions

- The frontend build uses a lockfile-based install in the Dockerfile (e.g., install from lock file when present); the fix is to regenerate and commit the lock file so it matches the manifest.
- The database admin UI (Adminer) is acceptable as the chosen tool; no additional admin tools are required for this feature.
- The Compose file already defines backend and database services; adding one more service (admin UI) and fixing the frontend build are in scope.
- Node (and optionally npm) version in the frontend Docker image MUST be pinned in the Dockerfile to avoid version skew between local and CI/Compose.

## Out of scope

- Other database admin UIs (e.g. pgAdmin, phpMyAdmin for other databases) are not in scope for this feature; only Adminer is delivered.

## Sub-specs

- **[Docker runtime fixes](subspecs/docker-runtime-fixes/spec.md)** — Fix backend container (uvicorn not in PATH) and frontend port 80 binding on Windows so that `docker compose up --build` starts all services successfully.
- **[Docker and dependencies alignment](subspecs/docker-deps-alignment/spec.md)** — Align frontend Docker Node version with dependency engine requirements (e.g. >=20.19) to eliminate EBADENGINE warnings and ensure reproducible, maintainable builds; optionally clarify Docker and Compose pattern and documentation.

## Dependencies

- Current spec depends on the application and Compose setup from prior specs (e.g., backend, frontend, PostgreSQL). The fix and Adminer addition build on that existing stack.
