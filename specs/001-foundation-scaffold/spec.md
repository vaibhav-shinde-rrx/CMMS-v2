# Feature Specification: Phase 1 — Foundation Scaffold

**Feature Branch**: `001-foundation-scaffold`  
**Created**: 2026-03-06  
**Status**: Draft  
**Input**: Greenfield CMMS web portal Phase 1 — foundational scaffold (project structure, backend health, frontend shell, Docker, CI, documentation). Aligned with project constitution at `.specify/memory/constitution.md`.

## Clarifications

### Session 2026-03-06

- Q: When a user navigates to the protected route stub in Phase 1 (no real auth), what should they see or experience? → A: Show a placeholder message or page (e.g. "Protected area – authentication in Phase 3") with no redirect.
- Q: For Phase 1, should the backend CI job run tests at all, and if so, how? → A: Include a single placeholder test (e.g. health endpoint returns 200) that passes so the test harness is exercised in CI.
- Q: For Phase 1, should the public route be a landing page, a login placeholder, or is either acceptable? → A: Either (implementer's choice) — one placeholder public route, type not specified.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - One-Command Local Stack (Priority: P1)

As a developer, I clone the repo, copy `.env.example` to `.env`, run a single command to start the stack, and have the backend and frontend running locally within a few minutes.

**Why this priority**: Without a repeatable local run, no other development or validation is possible.

**Independent Test**: Run the documented setup steps on a clean machine; confirm backend and frontend respond in the browser within a few minutes.

**Acceptance Scenarios**:

1. **Given** a fresh clone and no prior setup, **When** I copy `.env.example` to `.env` and run the single start command, **Then** backend and frontend services are up and reachable.
2. **Given** the stack is running, **When** I open the backend health URL, **Then** I receive a successful liveness response.
3. **Given** the stack is running, **When** I open the frontend URL, **Then** I see the placeholder or landing content. **Given** I navigate to the protected route stub, **When** the page loads, **Then** I see a placeholder message (e.g. "Protected area – authentication in Phase 3") with no redirect.

---

### User Story 2 - Clear Structure and Scripts (Priority: P2)

As a developer, I see a clear folder structure that matches the project’s governance, and I can run lint, test, and documentation scripts locally and in automation.

**Why this priority**: Predictable layout and scriptable quality gates enable safe collaboration and CI.

**Independent Test**: Navigate the repository; run each documented script from the project root and confirm it completes (lint/format, type check, build docs).

**Acceptance Scenarios**:

1. **Given** the repository root, **When** I inspect the directory tree, **Then** I see the prescribed backend, frontend, and root layout with visible placeholders so the structure is navigable.
2. **Given** the repository, **When** I run the documented lint/format and type-check commands, **Then** they complete and report pass or fail.
3. **Given** the repository, **When** I run the documentation build script, **Then** documentation builds successfully and is available in the documented output location.

---

### User Story 3 - CI Blocks Merge on Failure (Priority: P3)

As a reviewer, I rely on CI to run on every push and pull request, and merge is blocked until lint, type check, and container build pass.

**Why this priority**: Enforces quality and buildability before code is merged.

**Independent Test**: Open a PR; confirm workflow runs and merge is blocked when a job fails; fix the failure and confirm merge is allowed when all jobs pass.

**Acceptance Scenarios**:

1. **Given** a push or pull request targeting the main branch, **When** the workflow runs, **Then** backend lint/format, backend type check, backend test (e.g. health endpoint), frontend lint, frontend type check, and container build jobs execute.
2. **Given** any of those jobs fail, **When** branch protection is configured, **Then** merge is blocked until the failures are resolved.
3. **Given** all jobs pass and branch protection requires approval, **Then** merge is allowed after the required approval.

---

### Edge Cases

- What happens when `.env` is missing? Setup documentation must state that copying `.env.example` to `.env` is required; the stack may fail fast with a clear message if required variables are absent.
- What happens when required ports are in use? Documentation should list required ports; operators must resolve conflicts (e.g. stop other services or change ports via override).
- What happens when the database is not yet available? Backend must start and serve liveness; readiness may succeed without a database in this phase (stub or deferred DB check) so the stack can come up for frontend and health checks.

## Requirements *(mandatory)*

### Functional Requirements

**Project structure**

- **FR-001**: Repository MUST provide the prescribed root layout: backend, frontend, scripts, and any other governance-mandated top-level directories.
- **FR-002**: Backend MUST expose the prescribed app subdirectories (API, core, db, models, schemas, services, tasks, utils, and repositories under db) with minimal placeholders or package markers so the structure is visible and navigable.
- **FR-003**: Frontend MUST expose the prescribed src subdirectories (client, components, contexts, hooks, lib, pages, services, utils) and tests with minimal placeholders so the structure is visible and navigable.
- **FR-004**: Root scripts directory MUST contain cross-cutting scripts for client generation, test, lint, and documentation build, runnable in automation and on Windows (PowerShell or Git Bash).

**Backend foundation**

- **FR-005**: Backend MUST expose a versioned API prefix (e.g. `/api/v1/`) and a minimal router so the versioning pattern is in place.
- **FR-006**: Backend MUST provide health endpoints: a liveness endpoint (e.g. GET `/health`) and a readiness endpoint (e.g. GET `/ready`). Readiness MAY succeed without a database in this phase (stub or skip DB check until a later phase).
- **FR-007**: Backend MUST load configuration from environment and optional `.env` using a validated settings pattern; required variables MUST be documented in `.env.example` with placeholders (no real secrets).
- **FR-008**: Backend MUST emit structured JSON logging from startup so that observability patterns are established early.
- **FR-009**: Backend MUST NOT depend on a database or ORM in this phase; no persistence layer is required for the backend to start and serve health.

**Frontend scaffold**

- **FR-010**: Frontend MUST provide a build and dev pipeline with strict TypeScript, a utility-first CSS approach, and an installed UI component library as per project governance.
- **FR-011**: Frontend MUST provide type-safe routing and a server-state library as per project governance.
- **FR-012**: Frontend MUST include at least one placeholder public route (landing or login placeholder—implementer's choice) and one protected route stub. When the protected route is visited (no real auth in this phase), the app MUST show a placeholder message or page (e.g. "Protected area – authentication in Phase 3") with no redirect. No real authentication or API client is required in this phase, only routing and a layout shell.

**Docker and local run**

- **FR-013**: A backend container image MUST be buildable via a multi-stage Dockerfile (dependency install then application); Python and dependencies managed per project standards.
- **FR-014**: A frontend container image MUST be buildable via a multi-stage Dockerfile (build then static serve).
- **FR-015**: A compose file MUST define services for backend, frontend, and a database (for later phases); an optional admin tool (e.g. Adminer) MAY be included.
- **FR-016**: A local override compose file MUST support volume mounts for hot reload and optional debug ports.
- **FR-017**: A single command MUST bring the full stack up on a Windows host with Docker Desktop; backend MUST start and serve health without requiring the database to be ready (or readiness is stubbed).
- **FR-018**: `.env.example` MUST list all variables required to run the stack, with placeholder values only (no real secrets).

**CI (GitHub Actions)**

- **FR-019**: A workflow MUST run on push and pull request to the main branch.
- **FR-020**: Workflow MUST include jobs: backend (dependency install, lint, format check, type check, at least one placeholder test that passes—e.g. GET health returns 200—so the test harness runs in CI, dependency audit); frontend (install, lint, type check, dependency audit); Docker build for backend and frontend images.
- **FR-021**: Branch protection SHOULD require CI pass and at least one approval before merge to main.

**Documentation and scripts**

- **FR-022**: Documentation MUST be buildable from source via a documented script (e.g. MkDocs with a docstring plugin); script MUST be runnable in automation and on Windows.
- **FR-023**: An ADR directory and template MUST exist; the first ADR MUST document the stack choices (backend framework, frontend framework, database, containerization).
- **FR-024**: Root, backend, and frontend READMEs MUST describe setup and quick start so a new developer can run the stack and scripts.

### Key Entities

This feature establishes structure and runbooks only. No domain entities (users, assets, work orders, etc.) are in scope; those are introduced in later phases.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Repository structure matches project governance; all prescribed directories are present with placeholders or package markers so the layout is visible and navigable.
- **SC-002**: A single documented command brings up backend, frontend, database (and optional admin tool) on Windows with Docker Desktop; completion within a few minutes on a typical developer machine.
- **SC-003**: GET liveness and GET readiness respond successfully; backend starts without requiring the database (or readiness is stubbed for this phase).
- **SC-004**: Frontend builds and serves; at least one placeholder public route and one protected route stub exist and are reachable via the routing layer.
- **SC-005**: CI runs on push/PR: backend lint, format, type check, at least one backend test (e.g. health endpoint) passing, and dependency audit pass; frontend lint, type check, and dependency audit pass; backend and frontend Docker images build successfully.
- **SC-006**: Cross-cutting scripts (client generation, test, lint, documentation build) run successfully in CI and on Windows (PowerShell or Git Bash).
- **SC-007**: Documentation build produces output in the documented location; ADR-001 exists and documents stack choices (backend, frontend, database, containers).

## Out of Scope

- Database models, migrations, or ORM (Phase 2).
- Authentication or JWT (Phase 3).
- Domain entities beyond project layout (Phase 4+).
- Production deployment or cloud-specific configuration.
- Generated API client (no backend API contract beyond health in this phase).

## Assumptions

- The project constitution (`.specify/memory/constitution.md`) is the source of truth for folder structure, stack choices, and Phase 0 constraints; this spec aligns with Principles I–XIII and Phase 0 scope.
- Local development is performed on Windows with Docker Desktop; scripts must work in CI (typically Linux) and on Windows via PowerShell or Git Bash.
- The database service is present in the compose file for future phases but is not required for the backend to start or for readiness in this phase.
- Branch protection (CI pass + approval) is configured in the repository settings; the spec does not enforce it technically beyond documenting the expectation.

## Dependencies

- Git repository and branch `001-foundation-scaffold`.
- Project constitution and design system in `.specify/memory/` for alignment and future frontend styling.
- No external services or APIs; all tooling (linters, formatters, type checkers, doc generators) is chosen per constitution or this spec.
