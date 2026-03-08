# Tasks: Docker Compose Build Fix and Adminer

**Input**: Design documents from `specs/003-docker-build-adminer/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Not requested in the feature specification; no test tasks included.

**Organization**: Tasks are grouped by user story (US1 = Full stack build, US2 = Adminer) for independent implementation and validation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story (US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/`, `backend/app/`
- **Frontend**: `frontend/`, `frontend/package.json`, `frontend/package-lock.json`
- **Docker**: `docker/backend.Dockerfile`, `docker/frontend.Dockerfile`
- **Compose**: `compose.yml`, `compose.override.yml` (root)
- **Spec docs**: `specs/003-docker-build-adminer/quickstart.md`, `specs/003-docker-build-adminer/contracts/compose-services.md`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify project structure and prerequisites for this feature

- [x] T001 Verify project structure per plan: `backend/`, `frontend/`, `docker/`, `compose.yml` at repo root and `frontend/package.json` exists
- [x] T002 [P] Ensure `.env.example` exists at repo root and documents `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, and optional `ADMINER_PORT` for Compose

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Ensure base Compose and Docker layout so US1 and US2 can proceed

**Checkpoint**: Foundation ready — user story implementation can begin

- [x] T003 Verify `compose.yml` defines services `backend`, `frontend`, `postgres` with correct build context and `docker/backend.Dockerfile`, `docker/frontend.Dockerfile` exist and are referenced

---

## Phase 3: User Story 1 - Full Stack Starts via Docker Compose (Priority: P1) — MVP

**Goal**: Frontend build completes successfully; `docker compose build` (and `docker compose up --build`) succeeds with no dependency mismatch errors. Lock file and Node version are aligned for reproducible installs.

**Independent Test**: Run `docker compose build` (or `docker compose up --build`). All service images build; frontend build step completes without `EUSAGE` or package.json/package-lock.json sync errors.

### Implementation for User Story 1

- [x] T004 [P] [US1] Regenerate `frontend/package-lock.json` by running `npm install` in `frontend/` (use Node 20 locally; e.g. `cd frontend && npm install`) and commit the updated lock file so it matches `frontend/package.json`
- [x] T005 [US1] Pin Node version in `docker/frontend.Dockerfile`: use a specific Node 20 LTS tag (e.g. `node:20.18-alpine`) for the builder stage and add a brief comment that the lock file must be generated with the same major Node version
- [ ] T006 [US1] Run `docker compose build` and confirm all images build successfully; confirm frontend image build runs `npm ci` without sync errors and completes the Vite build step
- [ ] T007 [US1] Run `docker compose up --build` and confirm backend, frontend, postgres (and adminer if present) start; confirm no dependency-related runtime errors (FR-007, SC-004)

**Checkpoint**: User Story 1 complete — full stack builds and starts; frontend build is reproducible

---

## Phase 4: User Story 2 - Database Admin UI Available in Stack (Priority: P2)

**Goal**: Adminer is in the Compose stack, starts by default, is reachable at a documented URL on localhost only, and operators can connect with backend DB credentials.

**Independent Test**: Start stack with `docker compose up`; open Adminer at documented URL; log in with `POSTGRES_USER`/`POSTGRES_PASSWORD`/`POSTGRES_DB` and view the application database.

### Implementation for User Story 2

- [x] T008 [P] [US2] Ensure `adminer` service exists in `compose.yml` per `specs/003-docker-build-adminer/contracts/compose-services.md`: service name `adminer`, image `adminer` (e.g. `adminer:latest`), container port 8080, host binding `127.0.0.1:${ADMINER_PORT:-8080}:8080`, `depends_on: postgres`; add or keep a one-line comment listing URL and localhost-only binding
- [x] T009 [US2] Document Adminer in `specs/003-docker-build-adminer/quickstart.md`: URL (e.g. `http://127.0.0.1:8080`), optional `ADMINER_PORT`, login steps (System: PostgreSQL, Server: `postgres`, Username/Password/Database from `POSTGRES_USER`/`POSTGRES_PASSWORD`/`POSTGRES_DB`), and note that the UI is localhost-only
- [ ] T010 [US2] Run `docker compose up` (or `docker compose up --build`), open Adminer at the documented URL, and verify login with backend DB credentials and ability to view the database (SC-003)

**Checkpoint**: User Story 2 complete — Adminer is in stack, documented, and usable

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Documentation and final validation

- [x] T011 [P] Ensure `compose.yml` comments for the Adminer service clearly state port and localhost-only binding (e.g. "Adminer: DB admin UI at http://127.0.0.1:8080 (or ADMINER_PORT). Localhost-only binding.")
- [ ] T012 Run full quickstart flow from `specs/003-docker-build-adminer/quickstart.md`: env setup, `docker compose up --build`, verify frontend build, verify Adminer access; confirm no regressions (lint/type-check if run locally)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately
- **Phase 2 (Foundational)**: Depends on Phase 1 — blocks user stories
- **Phase 3 (US1)**: Depends on Phase 2 — MVP (lock file + Dockerfile pin + build success)
- **Phase 4 (US2)**: Depends on Phase 2; can run after or in parallel with US1 (Adminer may already be in compose)
- **Phase 5 (Polish)**: Depends on US1 and US2 being complete

### User Story Dependencies

- **US1 (P1)**: No dependency on US2. Delivers: lock file sync, Node pin, successful Compose build.
- **US2 (P2)**: No dependency on US1. Delivers: Adminer in compose, documented URL/credentials, localhost-only.

### Within Each User Story

- US1: T004 (lock file) → T005 (Dockerfile pin) → T006–T007 (build/run verification)
- US2: T008 (compose) and T009 (quickstart) can be parallel; T010 (manual verification) after

### Parallel Opportunities

- T002 can run in parallel with T001
- T004 (lock file) and T008 (Adminer in compose) can be done in parallel if two people work on US1 and US2
- T009 (quickstart) and T008 (compose) can run in parallel
- T011 can run in parallel with other polish

---

## Parallel Example: User Story 1

```bash
# After Phase 2:
# Single developer: T004 → T005 → T006 → T007
# Lock file must be committed before T006 (Docker build).
```

## Parallel Example: User Story 2

```bash
# After Phase 2:
# T008 (compose) and T009 (quickstart docs) can be done in parallel
# Then T010 (manual verification)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup) and Phase 2 (Foundational)
2. Complete Phase 3 (US1): T004 → T005 → T006 → T007
3. **STOP and VALIDATE**: Run `docker compose build` and `docker compose up --build`; confirm frontend build and no dependency errors
4. Commit lock file and Dockerfile changes

### Incremental Delivery

1. Setup + Foundational → T001–T003
2. US1 → Build and run stack successfully (MVP)
3. US2 → Adminer in stack and documented
4. Polish → Quickstart and comments

### Suggested Order (Single Developer)

1. T001, T002, T003  
2. T004 (regenerate lock file), T005 (pin Node), T006, T007  
3. T008, T009, T010  
4. T011, T012  

---

## Notes

- [P] tasks use different files or can be reordered without breaking dependencies
- [US1]/[US2] map tasks to spec user stories for traceability
- No test tasks: spec does not require new tests for this feature
- Commit after T004 (lock file) and after T005 (Dockerfile) so CI and others get reproducible builds
- If Adminer is already in `compose.yml`, T008 is "verify and comment" only
