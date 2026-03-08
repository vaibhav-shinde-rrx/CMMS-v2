# Feature Specification: Docker Stack Reliable Startup

**Feature Branch**: `004-docker-stack-startup`  
**Created**: 2026-03-06  
**Status**: Draft  
**Input**: User description: "I am fixing Docker Compose so that docker compose up --build reliably starts the full stack (backend, frontend, postgres, adminer). Constitution at .specify/memory/constitution.md (Principle VII). Backend MUST find uvicorn on PATH; fix override mount to use app-only mount so container keeps its venv. Frontend image MUST build and serve. Backend MAY use env_file and depends_on postgres. DATABASE_URL with % must work: escape % when setting sqlalchemy.url in backend/alembic/env.py. Changes limited to Dockerfiles, compose, docs, and env.py escaping. No requirements.txt."

## Clarifications

### Session 2026-03-06

- Q: When the backend runs migrations at startup and Postgres is not yet ready, how should the backend behave? → A: Retry with backoff for a bounded time (e.g. 30–60 seconds), then fail if still not ready.
- Q: Should the spec define an explicit maximum time for "stack reachable" for acceptance/test automation? → A: Yes: define an explicit maximum (e.g. 5 minutes from up to stack reachable) and reference it in success criteria or assumptions.
- Q: Should this spec require the frontend to declare depends_on: backend so startup order is guaranteed? → A: Yes: require frontend to depend on backend (e.g. depends_on: backend with start or healthy condition) so startup order is guaranteed.
- Q: Should the backend MUST (not MAY) declare depends_on postgres so startup order is always defined? → A: Yes: require backend to declare depends_on postgres (e.g. with condition: service_started) so startup order is always defined.
- Q: When startup fails, should the spec require that documentation explain how to identify which service failed? → A: Yes: require docs to describe how to identify which service failed (e.g. compose output, logs, or status commands).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - One-Command Full Stack Startup (Priority: P1)

As a developer, I run `docker compose up --build` and the backend and frontend are reachable (e.g. backend health endpoint and frontend UI) within 5 minutes, without "uvicorn not found", backend startup crash from configuration, or frontend build failures.

**Why this priority**: Without reliable one-command startup, every developer and CI run is blocked.

**Independent Test**: Run `docker compose up --build` from repo root with no override (or override that does not mount over the backend root). Verify backend health returns success and frontend serves the app.

**Acceptance Scenarios**:

1. **Given** a clean repo with compose and Dockerfiles in place, **When** I run `docker compose up --build`, **Then** all services (backend, frontend, postgres, adminer) start and the backend health endpoint returns success and the frontend is reachable.
2. **Given** DATABASE_URL contains URL-encoded characters (e.g. password with `@` encoded as `%40`), **When** the backend starts and runs migrations at startup, **Then** startup completes without configuration interpolation errors and the backend serves requests.

---

### User Story 2 - Local Override With Hot Reload Without Breaking Backend (Priority: P2)

As a developer, I can use an override that mounts only backend application code for hot reload, so that the container still runs the server binary from the image (e.g. uvicorn) and I see host code changes without restarting the container.

**Why this priority**: Enables productive local development while keeping the stack reproducible.

**Independent Test**: Apply an override that mounts only application code (e.g. `./backend/app:/app/app`), run `docker compose up --build`, and confirm backend starts and serves; change a file under the mounted path and confirm behavior updates (hot reload).

**Acceptance Scenarios**:

1. **Given** an override that mounts only backend app code (not the full backend directory), **When** I run `docker compose up --build`, **Then** the backend container starts and serves (e.g. health returns success) and the server binary comes from the image, not the host.
2. **Given** the same override, **When** I change a source file under the mounted app path, **Then** the running backend picks up the change (hot reload) without needing to rebuild the image.

---

### User Story 3 - Documentation for Startup and Override Rules (Priority: P3)

As a developer, I can read documentation that explains one-command startup and the rule that overrides must not mount over the backend root so the container keeps its virtual environment.

**Why this priority**: Prevents future overrides from reintroducing the "uvicorn not found" failure.

**Independent Test**: Read the documented steps; copy env example to .env before first run; run `docker compose up --build`; confirm the docs state that overrides must not mount over the full backend root.

**Acceptance Scenarios**:

1. **Given** I am new to the project, **When** I follow the docs (e.g. copy .env.example to .env before first run), **Then** I can start the full stack with one command.
2. **Given** I need to use a local override, **When** I read the documentation, **Then** it clearly states that the override MUST NOT mount over the backend root so the container keeps its built virtual environment.

---

### Edge Cases

- What happens when DATABASE_URL contains one or more percent signs (e.g. URL-encoded password)? Migration and startup must succeed; the system must escape percent when passing the URL into the migration/config layer that interprets `%` as interpolation.
- What happens when no override is used? The stack must start using only the images and compose base file; backend and frontend must use their image-built dependencies.
- What happens when the frontend lock file or Node version does not match what the frontend image expects? The frontend image build must align with the lock file and Node version so `npm ci` and build succeed in the image (or 003 already ensures this and no regression is introduced).
- What happens when Postgres is not yet accepting connections when the backend starts? The backend MUST retry connecting or running migrations with backoff for a bounded time (e.g. 30–60 seconds); if still not ready after that, it MUST exit with failure (no indefinite block).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Running the single compose build-and-up command MUST start all services (backend, frontend, postgres, adminer) and the backend MUST serve (e.g. health endpoint returns success) and the frontend MUST be reachable.
- **FR-002**: The backend container MUST find the server binary (e.g. uvicorn) on PATH at runtime; the image’s virtual environment MUST not be overwritten by a volume mount that replaces the entire backend root.
- **FR-003**: Any local-development override MUST mount only application code (e.g. backend app directory into the container app path), not the full backend root, so the container retains its image-built virtual environment.
- **FR-004**: When startup runs migrations and the connection URL contains percent characters (e.g. URL-encoded password), the migration/config layer MUST receive the URL without interpolation errors; the spec requires escaping percent as double-percent when setting the database URL in the migration config (e.g. in `backend/alembic/env.py` for `sqlalchemy.url`) so any URL-encoded password works.
- **FR-005**: The frontend image MUST build successfully and the frontend service MUST serve the application (or static build); if an earlier spec fixed lock/Node alignment, no regressions are introduced; otherwise the frontend Dockerfile and lock file MUST be aligned so install and build succeed in the image.
- **FR-006**: Backend MAY use an env file (e.g. `.env`) when present so DATABASE_URL and other variables are available in the container.
- **FR-007**: Backend MUST declare a dependency on postgres (e.g. `depends_on: postgres` with `condition: service_started`) so startup order is well-defined. When the backend runs migrations at startup and Postgres is not yet ready, the backend MUST retry with backoff for a bounded time (e.g. 30–60 seconds) and MUST fail (exit non-zero) if still not ready after that period.
- **FR-008**: Ports and service names MUST follow existing compose contracts (no new services beyond what 001/003 define). Frontend MUST declare a dependency on the backend (e.g. `depends_on: backend` with a start or healthy condition) so the frontend does not start before the backend is ready.
- **FR-009**: Documentation (e.g. README or quickstart) MUST state: copy the env example to `.env` before first run; that overrides MUST NOT mount over the backend root so the container keeps its virtual environment; and how to identify which service failed when startup fails (e.g. compose output, container logs, or status commands).
- **FR-010**: Changes are limited to Dockerfiles, compose files, documentation, and the migration config escaping for the database URL; no other business logic; no introduction of requirements.txt; backend remains on uv and pyproject.toml per constitution.

### Key Entities

- **Stack services**: Backend, frontend, postgres, adminer — as defined by existing compose contracts; no new services.
- **Override file**: Optional local compose override used for development; must not replace the backend root in the container so the image’s venv remains.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Backend container starts and serves (e.g. GET /health returns success) when no override is used; stack reachable within 5 minutes for acceptance purposes.
- **SC-002**: Backend container starts and serves when an override mounts only the backend app directory (e.g. `./backend/app:/app/app`), not the full `./backend:/app`.
- **SC-003**: Backend startup and migrations succeed when DATABASE_URL contains percent (e.g. password with `@` encoded as `%40`); migration config escapes percent when setting the database URL so no interpolation error occurs.
- **SC-004**: Frontend image builds and the frontend service serves the app (or static build); frontend starts after backend is up (compose declares frontend depends_on backend with start or healthy condition).
- **SC-005**: Documentation describes the one-command startup and the override mount rule (do not mount over backend root so the container keeps its venv).

## Out of Scope

- Introducing requirements.txt or changing backend dependency tooling (uv and pyproject.toml only).
- Changing application code or API contracts.
- Adding new services beyond what 001/003 define.

## Assumptions

- Specs 001 (foundation scaffold) and 003 (Docker build and Adminer) define the current compose services, Dockerfiles, and contracts; this spec fixes startup reliability within that structure.
- Constitution Principle VII (Docker & Build Reproducibility) and the project stack (uv, pyproject.toml for backend; Node/npm for frontend) are unchanged.
- Local development uses Docker Desktop on Windows as the primary environment; one-command startup is the target.
- Stack is considered reachable for acceptance when the backend health endpoint and frontend are available within 5 minutes of starting the compose build-and-up command (reference for test timeouts).
