# Sub-Spec: Docker and Dependencies Alignment (Node Engine + Build Reproducibility)

**Parent spec**: [003-docker-build-adminer](../../spec.md)  
**Created**: 2026-03-06  
**Status**: Draft  
**Input**: Properly handle Docker and frontend dependencies so that the containerized frontend build is reproducible, free of dependency-engine warnings, and aligned with declared package requirements. Observed issue: the frontend image uses Node 20.18 while some dependencies require Node >=20.19 (e.g. @tanstack/react-router, @tanstack/history, eslint-visitor-keys), producing npm EBADENGINE warnings during `npm ci`. Builds may still succeed but warnings indicate version drift and future break risk. Goal: align the frontend Docker image Node version with dependency engine requirements and adopt a clear, maintainable Docker and Compose pattern so the stack builds and runs reliably for all developers and CI.

## Clarifications

### Session 2026-03-06

- Q: Which Node version should the frontend Docker image use? → A: Pin to the minimum version that satisfies current dependency engine requirements (e.g. node:20.19-alpine).
- Q: For this subspec, should we change the Compose port layout or only document the current one? → A: Document current layout only; keep ports in main compose; document ports and override usage; no compose restructuring.
- Q: Should the frontend Dockerfile use a 3-stage pattern or stay 2-stage? → A: Use 3-stage (install → build → serve): install runs npm ci only, build copies source and runs build, serve is nginx.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Frontend Build Without Engine Warnings (Priority: P1)

As a developer or operator, I run `docker compose build` (or `docker compose up --build`) so that the frontend image builds with dependency install (`npm ci`) completing without unsupported-engine warnings. The Node version in the frontend Docker image must satisfy the engine requirements declared by the frontend dependencies.

**Why this priority**: Engine warnings indicate the runtime does not match what dependencies expect; resolving this prevents future breakage and keeps builds reproducible and predictable.

**Independent Test**: Run `docker compose build` for the frontend service; the build log must not show npm EBADENGINE or "Unsupported engine" for the Node version in use. `npm ci` and the frontend build step must complete successfully.

**Acceptance Scenarios**:

1. **Given** the current frontend dependency manifest and lock file, **When** the frontend Docker image is built, **Then** the Node version in the image satisfies all dependency engine requirements (e.g. >=20.19 where required) and no EBADENGINE warnings appear.
2. **Given** a clean clone, **When** I run `docker compose build`, **Then** the frontend image builds successfully and the install step uses a Node version that matches or exceeds the strictest engine requirement in the dependency tree.
3. **Given** the updated Dockerfile, **When** CI or another developer runs the same build, **Then** the result is consistent and no engine-related warnings are introduced.

---

### User Story 2 - Reproducible and Maintainable Docker Setup (Priority: P2)

As a developer or operator, I want a clear, documented Docker and Compose setup so that dependency install order, layer caching, and port mappings are predictable and easy to maintain. The frontend build should use a deterministic install (e.g. `npm ci`) with a single, pinned Node version; the Compose configuration should make it obvious where ports are defined (e.g. base vs override) so local and CI behavior is consistent.

**Why this priority**: Reduces context transfer and "works on my machine" issues; makes it easier to onboard new developers and debug build failures.

**Independent Test**: Follow the documented Docker and Compose pattern; run `docker compose up --build` and confirm all services start. Documentation (e.g. quickstart or README) describes how to build, which Node version is used for the frontend, and how port overrides work (e.g. for Windows).

**Acceptance Scenarios**:

1. **Given** the frontend Dockerfile, **When** I read it, **Then** it uses a 3-stage pattern (install → build → serve), the Node version is explicitly pinned (e.g. 20.19-alpine), and the install stage uses a lockfile-based install (`npm ci`) so that builds are reproducible.
2. **Given** the Compose files, **When** I run the stack, **Then** port mappings and service startup are consistent with documentation; main compose keeps current port definitions and documentation describes which ports are used and how an override can change them (e.g. for Windows).
3. **Given** a change to a frontend dependency that tightens the engine requirement, **When** the lock file is updated, **Then** the Dockerfile Node version can be updated in one place and the build remains green.

---

### Edge Cases

- What if a future dependency requires Node 22 or 24? The Dockerfile should pin a specific tag (e.g. 20.19-alpine or 22-alpine) so that upgrading is a single, documented change.
- What if local developers use a different Node version than the image? Document the required Node version (e.g. in README or .nvmrc) so lock file generation matches the image.
- What if the base image digest is used for maximum reproducibility? Pinning by digest is acceptable; the spec requires satisfying engine requirements and reproducibility, not a specific pin format.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The frontend Docker image MUST use a Node runtime version that satisfies the strictest engine requirement declared by the frontend dependencies (e.g. Node >=20.19 where packages require it), so that `npm ci` (or equivalent) runs without EBADENGINE or unsupported-engine warnings.
- **FR-002**: The Node version used in the frontend Dockerfile MUST be explicitly pinned to the minimum that satisfies current dependency engine requirements (e.g. `node:20.19-alpine`), by tag or digest, so that builds are reproducible across environments and over time.
- **FR-003**: The frontend container build MUST use a lockfile-based install (e.g. `npm ci`) when a lock file is present; the lock file MUST be generated with a Node version that satisfies the same engine requirements as the Docker image.
- **FR-004**: The Docker and Compose setup MUST be documented so that developers know which Node version is used for the frontend build, how to regenerate the lock file correctly, and how port mappings work; main compose retains current port definitions and documentation describes ports and override usage (no compose restructuring in this subspec).
- **FR-005**: Changes made for this sub-spec MUST NOT introduce new build or runtime failures; existing successful builds and service startup must remain valid (no regressions).

### Key Entities

- **Frontend dependency manifest and lock file**: Define dependencies and exact versions; some packages declare Node engine requirements (e.g. >=20.19). The Docker image Node version must meet those requirements.
- **Frontend Dockerfile**: Uses a 3-stage pattern (install → build → serve); defines the Node base image (pinned to minimum satisfying engine requirements) and install/build steps; install stage uses `npm ci` for reproducibility.
- **Compose configuration**: Defines services and optionally port mappings; documentation should clarify base vs override behavior for ports.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Running `docker compose build` for the frontend service produces no npm EBADENGINE or "Unsupported engine" warnings in the build output.
- **SC-002**: The frontend image builds successfully on a clean clone with the same Node version pin and lock file; any developer or CI running the same commands gets a successful, warning-free frontend build.
- **SC-003**: Documentation (quickstart, README, or Dockerfile comments) states the Node version used for the frontend build and how to align local lock file generation with that version.
- **SC-004**: No regressions: existing `docker compose up --build` behavior (backend, frontend, postgres, Adminer) continues to work; lint and type checks remain passing if run.

## Assumptions

- The parent spec (003) has already addressed lock file sync and Adminer; this sub-spec focuses on Node version alignment and optional Docker/Compose clarity.
- The frontend Docker image will pin to the minimum Node version that satisfies current engine requirements (e.g. 20.19-alpine); if dependencies are relaxed or tightened later, the Dockerfile pin can be updated in one place.
- The frontend Dockerfile will use a 3-stage pattern: install (npm ci only), build (copy source, npm run build), serve (nginx); Node pinned to minimum satisfying engine requirements (e.g. 20.19-alpine).
- Compose keeps the current port layout (ports in main compose); documentation describes which ports are used and how an override can change them (e.g. for Windows). No compose restructuring in this subspec.

## Out of Scope

- Backend Docker or runtime changes (covered by the docker-runtime-fixes sub-spec if needed).
- Changing frontend dependency versions or removing packages to satisfy an older Node version; the solution is to align the image with current requirements.
- Introducing new tooling (e.g. pnpm, yarn) unless the project constitution is updated.

## Dependencies

- Depends on parent spec 003-docker-build-adminer (Compose with backend, frontend, postgres, adminer; frontend build and Adminer in place). This sub-spec aligns Node and optionally refines Docker/Compose documentation and structure.
