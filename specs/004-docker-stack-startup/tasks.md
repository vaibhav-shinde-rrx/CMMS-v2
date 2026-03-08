# Tasks: Docker Stack Reliable Startup

**Input**: Design documents from `specs/004-docker-stack-startup/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: No test tasks in this feature (spec does not request TDD or explicit test tasks; verification is manual per quickstart).

**Organization**: Tasks are grouped by user story so each story can be implemented and verified independently.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/`, `frontend/`, `docker/`, `compose.yml`, `compose.override.yml` at repository root
- Docs: `README.md`, `specs/004-docker-stack-startup/quickstart.md`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify repository state and that all required files exist before making changes.

- [x] T001 Verify repository contains compose.yml, compose.override.yml, docker/backend.Dockerfile, docker/frontend.Dockerfile, backend/alembic/env.py, backend/app/main.py at repo root; fix or report if any missing.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Backend startup reliability and compose structure that ALL user stories depend on.

**⚠️ CRITICAL**: No user story work should begin until this phase is complete.

- [x] T002 Verify backend/alembic/env.py sets sqlalchemy.url with percent escaped (e.g. `db_url = settings.database_url.replace("%", "%%")` before `config.set_main_option("sqlalchemy.url", db_url)`); add or retain per research.md and FR-004.
- [x] T003 Implement retry with backoff (bounded 30–60 s total) for `alembic upgrade head` in backend/app/main.py lifespan: loop attempt migration, on failure sleep with backoff, then exit non-zero if still failing after limit; keep seed after successful migration per research.md and FR-007.
- [x] T004 Ensure compose.yml backend service has `depends_on: postgres: condition: service_started` and frontend has `depends_on: backend`; add backend `healthcheck` (e.g. GET http://localhost:8000/health, interval/timeout) and frontend `depends_on: backend: condition: service_healthy` in compose.yml per contract.
- [x] T005 Ensure compose.override.yml backend `volumes` use only `./backend/app:/app/app` (no `./backend:/app`); add inline comment that mounting full backend root MUST NOT be used so container keeps .venv in compose.override.yml.

**Checkpoint**: Foundation ready — backend can start with retry, compose order and override rule are in place; user story implementation can proceed.

---

## Phase 3: User Story 1 - One-Command Full Stack Startup (Priority: P1) 🎯 MVP

**Goal**: Running `docker compose up --build` starts all services and backend health and frontend are reachable within 5 minutes; DATABASE_URL with percent (e.g. %40) does not cause ConfigParser errors.

**Independent Test**: From repo root run `docker compose up --build` (no override or with override that does not mount over backend root). Confirm GET http://localhost:8000/health returns 200 and frontend at http://localhost:80 (or mapped port) within 5 minutes.

### Implementation for User Story 1

- [x] T006 [US1] Add or verify backend `healthcheck` in compose.yml that checks GET http://localhost:8000/health (use `wget -q -O /dev/null ...`, `python -c` with urllib, or install curl in docker/backend.Dockerfile as needed), with interval/start_period/timeout, so frontend can use condition: service_healthy in compose.yml.
- [x] T007 [P] [US1] Verify docker/frontend.Dockerfile runs `npm ci` and `npm run build` successfully; align Node version and lockfile if 003 regressed in docker/frontend.Dockerfile.
- [x] T008 [P] [US1] Verify docker/backend.Dockerfile preserves /app/.venv and CMD uses `uvicorn` on PATH (no full-context copy that overwrites .venv) in docker/backend.Dockerfile.
- [x] T009 [US1] Run manual verification from repo root: copy .env.example to .env if needed, run `docker compose up --build`, confirm GET http://localhost:8000/health returns 200 and frontend is reachable within 5 minutes; optionally set DATABASE_URL with password containing %40 and confirm backend starts without ConfigParser error per SC-001 and SC-003.

**Checkpoint**: User Story 1 complete — one-command startup works; stack reachable within 5 min; DATABASE_URL with % works.

---

## Phase 4: User Story 2 - Local Override With Hot Reload (Priority: P2)

**Goal**: With compose.override.yml that mounts only `./backend/app:/app/app`, backend starts and serves and hot reload picks up host code changes.

**Independent Test**: Use compose.override.yml with only backend volume `./backend/app:/app/app`; run `docker compose up --build`; confirm backend health 200; change a file under backend/app and confirm process reloads without image rebuild.

### Implementation for User Story 2

- [x] T010 [US2] Ensure compose.override.yml backend service has exactly `volumes: - ./backend/app:/app/app` (no additional mount of ./backend:/app) in compose.override.yml.
- [x] T011 [US2] Add or retain comment in compose.override.yml stating that overrides MUST NOT mount over full backend root (./backend:/app) so container keeps its built .venv and uvicorn on PATH in compose.override.yml.
- [x] T012 [US2] Run manual verification: with compose.override.yml applied, `docker compose up --build`; GET http://localhost:8000/health returns 200; edit a file under backend/app (e.g. add a log line) and confirm backend reloads per SC-002.

**Checkpoint**: User Story 2 complete — override with app-only mount works; hot reload works.

---

## Phase 5: User Story 3 - Documentation for Startup and Override Rules (Priority: P3)

**Goal**: Documentation states one-command startup, copy .env.example to .env, override mount rule, and how to identify which service failed when startup fails.

**Independent Test**: Read docs; follow steps (copy .env, docker compose up --build); confirm docs state override MUST NOT mount over backend root and describe how to see which service failed (compose output, docker compose ps, docker compose logs).

### Implementation for User Story 3

- [x] T013 [P] [US3] Add or update README.md (or project root docs) with a "Docker / Local stack" section: instruct to copy .env.example to .env before first run in README.md.
- [x] T014 [US3] Add one-command startup steps (`docker compose up --build`) and note that stack should be reachable within 5 minutes (backend health, frontend) in README.md or link to specs/004-docker-stack-startup/quickstart.md in README.md.
- [x] T015 [US3] Document override mount rule in README.md or specs/004-docker-stack-startup/quickstart.md: do not mount ./backend:/app; use ./backend/app:/app/app only so container keeps its virtual environment.
- [x] T016 [US3] Add "If startup fails" section in README.md or specs/004-docker-stack-startup/quickstart.md: how to identify failing service (compose output, `docker compose ps`, `docker compose logs <service>`) per FR-009.

**Checkpoint**: User Story 3 complete — docs enable one-command startup and prevent broken override; failure diagnosis documented.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation and consistency.

- [x] T017 Run quickstart validation: follow specs/004-docker-stack-startup/quickstart.md from repo root (copy .env, docker compose up --build, verify health and frontend, then test override rule and failure-diagnosis steps); confirm all steps succeed and docs match behavior.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — run first.
- **Foundational (Phase 2)**: Depends on Setup — blocks all user stories.
- **User Story 1 (Phase 3)**: Depends on Foundational — MVP.
- **User Story 2 (Phase 4)**: Depends on Foundational (override file content is in Foundational; US2 verifies behavior).
- **User Story 3 (Phase 5)**: Depends on Foundational; can run in parallel with US1/US2 (docs only).
- **Polish (Phase 6)**: Depends on all user stories being complete.

### User Story Dependencies

- **User Story 1 (P1)**: After Foundational only — no dependency on US2/US3.
- **User Story 2 (P2)**: After Foundational only — override content in T005; US2 verifies and documents.
- **User Story 3 (P3)**: After Foundational only — documentation only; can be done in parallel with US1/US2.

### Within Each User Story

- US1: T006–T008 can be done in any order (compose healthcheck, frontend Dockerfile, backend Dockerfile); T009 after those.
- US2: T010–T011 then T012 (verify).
- US3: T013–T016; T013 can be parallel with others; T014–T016 touch same doc files so order or single edit.

### Parallel Opportunities

- Phase 2: T002 and T004 can run in parallel (env.py vs compose.yml); T003 and T005 in parallel after T002 if desired (main.py vs compose.override.yml).
- Phase 3: T006, T007, T008 marked [P] where applicable — compose.yml, frontend.Dockerfile, backend.Dockerfile are independent.
- Phase 5: T013 [P] (README) can run in parallel with T014–T016 if splitting README vs quickstart edits.

---

## Parallel Example: User Story 1

```bash
# After Phase 2 complete, run in parallel:
Task T006: Add/verify backend healthcheck in compose.yml
Task T007: Verify/fix docker/frontend.Dockerfile
Task T008: Verify docker/backend.Dockerfile
# Then:
Task T009: Manual verification (stack up, health, frontend, DATABASE_URL %)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup  
2. Complete Phase 2: Foundational  
3. Complete Phase 3: User Story 1  
4. **STOP and VALIDATE**: Run `docker compose up --build`, confirm health and frontend within 5 min  
5. Proceed to US2/US3 or deploy

### Incremental Delivery

1. Setup + Foundational → base startup and override rule in place  
2. Add User Story 1 → validate one-command startup (MVP)  
3. Add User Story 2 → validate override and hot reload  
4. Add User Story 3 → docs complete  
5. Polish → quickstart validation

### Parallel Team Strategy

- After Foundational: one person can do US1 (compose + Dockerfile checks + manual verify), another US2 (override + verify), another US3 (docs).  
- Merge order: Foundational first; then US1, US2, US3 in any order; finally Polish.

---

## Notes

- [P] tasks use different files and have no ordering dependency.
- [Story] label links each task to spec user stories for traceability.
- No automated test tasks; verification is manual per quickstart and acceptance scenarios.
- Commit after each task or logical group; stop at any checkpoint to validate that story.
- All paths are relative to repository root (e.g. backend/app/main.py, compose.yml).
