# Tasks: Docker and Dependencies Alignment (subspec)

**Input**: Design documents from `specs/003-docker-build-adminer/subspecs/docker-deps-alignment/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Not requested in the feature specification; no test tasks included.

**Organization**: Tasks are grouped by user story (US1 = Frontend build without engine warnings, US2 = Reproducible and maintainable Docker setup).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story (US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- **Repo root**: `docker/frontend.Dockerfile`, `frontend/package.json`, `frontend/package-lock.json`, `compose.yml`, `compose.override.yml`
- **Subspec docs**: `specs/003-docker-build-adminer/subspecs/docker-deps-alignment/quickstart.md`, `specs/003-docker-build-adminer/subspecs/docker-deps-alignment/contracts/frontend-dockerfile.md`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify structure and ensure lock file is aligned with Node >=20.19 before changing the Dockerfile

- [x] T001 Verify project structure at repo root: `docker/`, `frontend/`, `frontend/package.json`, `frontend/package-lock.json`, `compose.yml` exist
- [x] T002 [P] Regenerate `frontend/package-lock.json` with Node >=20.19 (e.g. run `cd frontend && npm install` using Node 20.19+); commit the updated lock file if it changed so that Docker build uses the same engine

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Frontend Dockerfile must be 3-stage with Node 20.19-alpine and npm ci before US1 verification

**Checkpoint**: Foundation ready — user story implementation can begin

- [x] T003 Rewrite `docker/frontend.Dockerfile` to 3-stage per `specs/003-docker-build-adminer/subspecs/docker-deps-alignment/contracts/frontend-dockerfile.md`: (1) install stage FROM node:20.19-alpine, COPY frontend/package.json frontend/package-lock.json, RUN npm ci; (2) build stage FROM install, COPY frontend/ ., RUN npm run build; (3) serve stage FROM nginx:alpine, COPY --from=build /app/dist /usr/share/nginx/html, EXPOSE 80, CMD nginx

---

## Phase 3: User Story 1 - Frontend Build Without Engine Warnings (Priority: P1) — MVP

**Goal**: Frontend image builds with no npm EBADENGINE or Unsupported engine warnings; npm ci and build step complete successfully.

**Independent Test**: Run `docker compose build frontend`; build log must not show EBADENGINE or "Unsupported engine"; install and build steps complete.

### Implementation for User Story 1

- [x] T004 [US1] Run `docker compose build frontend` and confirm the build completes with no npm EBADENGINE or "Unsupported engine" warnings in the output (SC-001)
- [ ] T005 [US1] Run `docker compose up --build` and confirm backend, frontend, postgres, and Adminer start; confirm no regressions and frontend is reachable (SC-004, FR-005). *Note: Backend may fail with "uvicorn not in PATH" until docker-runtime-fixes subspec is applied.*

**Checkpoint**: User Story 1 complete — frontend builds without engine warnings; full stack runs

---

## Phase 4: User Story 2 - Reproducible and Maintainable Docker Setup (Priority: P2)

**Goal**: Documentation states Node version for frontend build, how to regenerate the lock file, and how port mappings work (main compose vs override).

**Independent Test**: Follow documented pattern; run `docker compose up --build` and confirm all services start; docs describe Node version, lock file, and ports.

### Implementation for User Story 2

- [x] T006 [P] [US2] Update or verify `specs/003-docker-build-adminer/subspecs/docker-deps-alignment/quickstart.md` and (if needed) parent quickstart or README: state Node 20.19 (or >=20.19) for frontend build, how to regenerate lock file with Node >=20.19, and that port mappings are in main `compose.yml` with optional `compose.override.yml` for overrides (e.g. Windows) (FR-004, SC-003)
- [x] T007 [US2] Verify `docker/frontend.Dockerfile` matches 3-stage contract and that documentation is consistent; run a final `docker compose build frontend` and `docker compose up --build` to confirm (SC-002)

**Checkpoint**: User Story 2 complete — Docker setup is documented and reproducible

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Full quickstart validation and regression check

- [x] T008 Run the full quickstart flow from `specs/003-docker-build-adminer/subspecs/docker-deps-alignment/quickstart.md`: Node/lock file note, `docker compose build frontend`, `docker compose up --build`, verify backend/frontend/Adminer; confirm lint/type-check still pass if run locally (SC-004)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately
- **Phase 2 (Foundational)**: Depends on Phase 1 — T003 requires lock file from T002
- **Phase 3 (US1)**: Depends on Phase 2 — Dockerfile must be 3-stage before build verification
- **Phase 4 (US2)**: Depends on Phase 2; can run after or in parallel with US1 (docs and verify)
- **Phase 5 (Polish)**: Depends on US1 and US2 being complete

### User Story Dependencies

- **US1 (P1)**: Depends on Phase 2 (3-stage Dockerfile). Delivers: no engine warnings, successful build and stack run.
- **US2 (P2)**: Depends on Phase 2. Delivers: documented Node version, lock file steps, port layout; no compose restructuring.

### Within Each User Story

- US1: T004 (build verify) → T005 (full stack verify)
- US2: T006 (docs) can be done in parallel with T007 prep; T007 (verify) after T006

### Parallel Opportunities

- T002 can run in parallel with T001
- T006 is [P] within Phase 4

---

## Parallel Example: User Story 1

```bash
# After Phase 2: T004 then T005 (sequential — build then full stack)
```

## Parallel Example: User Story 2

```bash
# T006 (docs) can be done while T007 (verify) is prepared; then T007
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (T001, T002) and Phase 2 (T003)
2. Complete Phase 3 (T004, T005)
3. **STOP and VALIDATE**: `docker compose build frontend` and `docker compose up --build` with no engine warnings and no regressions
4. Commit Dockerfile and lock file changes

### Incremental Delivery

1. Setup + Foundational → T001–T003
2. US1 → Build and stack verification (MVP)
3. US2 → Documentation and final verify
4. Polish → Full quickstart run

### Suggested Order (Single Developer)

1. T001, T002  
2. T003  
3. T004, T005  
4. T006, T007  
5. T008  

---

## Notes

- [P] tasks use different files or can be reordered without breaking dependencies
- [US1]/[US2] map tasks to spec user stories for traceability
- No test tasks: spec does not require new tests
- Commit after T002 (lock file) and after T003 (Dockerfile) so CI and others get reproducible builds
- Paths in task descriptions are relative to repo root unless otherwise stated
