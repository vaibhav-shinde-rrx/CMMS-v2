# Tasks: Phase 1 — Foundation Scaffold

**Input**: Design documents from `specs/001-foundation-scaffold/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story so each story can be implemented and tested independently. Paths follow plan.md (backend/app/, frontend/src/, scripts/, docs/, docker/).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story label (US1, US2, US3) for story phases only
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/app/`, `backend/tests/` (tests mirror app/ per Principle IX)
- **Frontend**: `frontend/src/`, `frontend/tests/`
- **Root**: `scripts/`, `docs/`, `docker/`, `compose.yml`, `compose.override.yml`, `.env.example`, `.github/workflows/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create repository layout and dependency manifests per constitution Principle V.

- [x] T001 Create root layout: `backend/`, `frontend/`, `scripts/`, `docs/`, `docker/`, `.github/workflows/` at repository root
- [x] T002 Create backend app structure with placeholders: `backend/app/api/`, `backend/app/core/`, `backend/app/db/`, `backend/app/db/repositories/`, `backend/app/models/`, `backend/app/schemas/`, `backend/app/services/`, `backend/app/tasks/`, `backend/app/utils/` (each with `__init__.py` or minimal placeholder)
- [x] T003 Create backend test structure mirroring app: `backend/tests/api/`, `backend/tests/core/` (and other mirrors as needed) with `__init__.py` in `backend/tests/`
- [x] T004 Create frontend src structure with placeholders: `frontend/src/client/`, `frontend/src/components/`, `frontend/src/contexts/`, `frontend/src/hooks/`, `frontend/src/lib/`, `frontend/src/pages/`, `frontend/src/services/`, `frontend/src/utils/` and `frontend/tests/`
- [x] T005 Create `backend/pyproject.toml` with uv, Python 3.12+, FastAPI, Pydantic v2, pytest, pytest-asyncio, ruff, mypy; add `backend/alembic/` placeholder or minimal env
- [x] T006 Create `frontend/package.json` with React 18+, Vite, TypeScript (strict), Tailwind CSS, shadcn/ui, TanStack Router, TanStack Query
- [x] T007 Create `.env.example` at repository root with all variables required for stack (backend URL, frontend port, postgres, etc.) using placeholder values only

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Backend health app, frontend routing shell, Docker, scripts, and docs so US1 and US2 can be verified. No user story work is needed beyond this for scaffold; US1/US2/US3 phases below verify and add CI.

**⚠️ CRITICAL**: Phase 2 must be complete before treating US1/US2/US3 as done.

- [x] T008 [P] Implement Pydantic v2 BaseSettings in `backend/app/core/config.py` (load from env and optional `.env`); document required vars in `.env.example`
- [x] T009 [P] Implement structured JSON logging from startup in `backend/app/core/` (e.g. `backend/app/core/logging.py` or in `backend/app/main.py`)
- [x] T010 Create FastAPI app entrypoint in `backend/app/main.py` that loads config, configures logging, and mounts routers
- [x] T011 Add versioned API router at `/api/v1/` and health routes GET `/health` and GET `/ready` in `backend/app/api/` (e.g. `backend/app/api/v1/__init__.py` and `backend/app/api/health.py` or under v1); health returns 200 and optional JSON; ready stubbed (no DB check)
- [x] T012 Add at least one passing test for GET `/health` returns 200 in `backend/tests/api/test_health.py` (or `backend/tests/core/` per mirror)
- [x] T013 [P] Configure Ruff and mypy for backend in `backend/pyproject.toml` (or `ruff.toml`, `mypy.ini`)
- [x] T014 [P] Initialize Vite + React + TypeScript (strict) project in `frontend/` with Tailwind CSS and shadcn/ui per constitution
- [x] T015 Configure TanStack Router and TanStack Query in `frontend/src/` (router config, query client)
- [x] T016 Add one public placeholder page (landing or login—implementer's choice) and one protected route stub that shows message "Protected area – authentication in Phase 3" with no redirect in `frontend/src/pages/` and wire routes in router
- [x] T017 [P] Create multi-stage `docker/backend.Dockerfile` (uv install, then run FastAPI); Python and deps per project standards
- [x] T018 [P] Create multi-stage `docker/frontend.Dockerfile` (npm ci, build, then nginx or static serve)
- [x] T019 [P] Create `compose.yml` with services backend, frontend, postgres; optionally adminer; and `compose.override.yml` with volume mounts for hot reload and optional debug ports
- [x] T020 [P] Add cross-cutting scripts in `scripts/`: `generate-client.sh` and `generate-client.ps1`, `lint.sh` and `lint.ps1`, `test.sh` and `test.ps1`, `build-docs.sh` and `build-docs.ps1` (runnable from repo root on Windows and in CI)
- [x] T021 [P] Add MkDocs config and build script: `docs/mkdocs.yml` (or repo root `mkdocs.yml`), ensure `scripts/build-docs.sh` (and `.ps1`) builds output to `docs/` (or documented location)
- [x] T022 [P] Create `docs/adr/` with ADR template and `docs/adr/001-stack-choices.md` documenting backend framework, frontend framework, database, containerization
- [x] T023 [P] Write root `README.md`, `backend/README.md`, and `frontend/README.md` with setup and quick start (clone, .env, single command to run stack, how to run scripts)

**Checkpoint**: Backend and frontend runnable; `docker compose up --build` brings up stack; scripts exist; docs build; READMEs describe setup.

---

## Phase 3: User Story 1 — One-Command Local Stack (Priority: P1) — MVP

**Goal**: Developer can clone, copy `.env.example` to `.env`, run one command, and have backend + frontend (and postgres) up within a few minutes; health and frontend placeholder + protected stub verified.

**Independent Test**: Run setup steps on clean machine; confirm backend and frontend respond; GET /health and GET /ready return 200; frontend shows public placeholder and protected stub message.

- [ ] T024 [US1] Verify `docker compose up --build` brings up backend, frontend, and postgres (and optional adminer) on Windows with Docker Desktop; backend starts without requiring DB
- [x] T025 [US1] Document required ports and one-command run in root README and `specs/001-foundation-scaffold/quickstart.md`; ensure `.env.example` and README state that copying to `.env` is required

**Checkpoint**: US1 acceptance scenarios pass: stack up, health OK, frontend placeholder and protected message visible.

---

## Phase 4: User Story 2 — Clear Structure and Scripts (Priority: P2)

**Goal**: Developer sees prescribed folder structure and can run lint, type-check, and documentation scripts locally and in automation.

**Independent Test**: Inspect directory tree; run documented lint/format and type-check commands; run documentation build script and confirm output location.

- [x] T026 [US2] Ensure backend lint and type-check runnable via `scripts/lint.sh` (or equivalent) and document in root README: `backend` Ruff + mypy commands
- [x] T027 [US2] Ensure frontend lint and type-check runnable via script or documented commands in root README: `frontend` ESLint + `tsc --noEmit`
- [x] T028 [US2] Verify `scripts/build-docs.sh` (and `.ps1`) produces documentation in documented output location; document in README

**Checkpoint**: US2 acceptance scenarios pass: structure visible; lint/format/type-check and build-docs complete successfully.

---

## Phase 5: User Story 3 — CI Blocks Merge on Failure (Priority: P3)

**Goal**: CI runs on push/PR to main; backend lint, format, type check, backend test, frontend lint, type check, Docker build; merge blocked when any job fails.

**Independent Test**: Open PR; workflow runs; fail a job and confirm merge blocked; fix and confirm merge allowed when all pass.

- [x] T029 [US3] Add GitHub Actions workflow in `.github/workflows/` (e.g. `ci.yml`): on push and pull_request to main, job backend (uv sync, Ruff check, Ruff format --check, mypy, pytest with at least one test e.g. health, pip-audit), job frontend (npm ci, lint, tsc --noEmit, npm audit), job Docker build (build backend and frontend images)
- [x] T030 [US3] Document branch protection expectation (CI pass + at least one approval) in root README or CONTRIBUTING.md

**Checkpoint**: US3 acceptance scenarios pass: workflow runs on push/PR; all jobs execute; branch protection documented.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation and consistency.

- [ ] T031 Run full quickstart flow (clone, .env, docker compose up, verify health and frontend) and fix any gaps
- [ ] T032 Ensure ADR template in `docs/adr/` and ADR-001 content complete; ensure generate-client script is present (may be no-op or placeholder until Phase 2+ when OpenAPI exists)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start first.
- **Phase 2 (Foundational)**: Depends on Phase 1 — creates runnable backend, frontend, Docker, scripts, docs. Blocks US1/US2/US3 verification.
- **Phase 3 (US1)**: Depends on Phase 2 — verification and documentation of one-command stack.
- **Phase 4 (US2)**: Depends on Phase 2 — verification and documentation of scripts and structure.
- **Phase 5 (US3)**: Depends on Phase 2 — adds CI workflow.
- **Phase 6 (Polish)**: Depends on Phases 3–5 — final validation.

### User Story Dependencies

- **US1 (P1)**: Delivered by Phase 2 + Phase 3 verification; no dependency on US2/US3.
- **US2 (P2)**: Delivered by Phase 2 + Phase 4 verification; no dependency on US3.
- **US3 (P3)**: Delivered by Phase 5; no dependency on US1/US2 for implementation (workflow runs backend/frontend/Docker from Phase 2).

### Parallel Opportunities

- Within Phase 1: T002, T003, T004 can be done in parallel after T001; T005, T006, T007 can run in parallel.
- Within Phase 2: T008–T013 (backend) can be parallelized by file; T014–T016 (frontend) can be parallelized; T017–T019 (Docker) can run in parallel; T020–T023 (scripts, docs, READMEs) can run in parallel where different files.
- Phases 3, 4, 5 can be done in parallel after Phase 2 (different owners) or in order 3 → 4 → 5.

---

## Implementation Strategy

### MVP First (User Story 1)

1. Complete Phase 1 (Setup).
2. Complete Phase 2 (Foundational).
3. Complete Phase 3 (US1 verification and docs).
4. **STOP and VALIDATE**: Run quickstart; confirm stack up, health, frontend placeholder and protected stub.
5. Demo or hand off.

### Incremental Delivery

1. Phase 1 + Phase 2 → runnable stack and scripts.
2. Phase 3 → US1 verified (one-command run).
3. Phase 4 → US2 verified (structure and scripts).
4. Phase 5 → US3 (CI and branch protection).
5. Phase 6 → polish and quickstart validation.

### Format Validation

- All tasks use checkbox `- [ ]`, task ID (T001–T032), [P] only where parallelizable, [US1]/[US2]/[US3] only in Phase 3/4/5, and include file paths or explicit scope in the description.
