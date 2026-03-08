# Tasks: Passlib and Bcrypt Compatibility for Docker Startup

**Input**: Design documents from `specs/006-own-auth-authorization/subspecs/passlib-bcrypt-compat/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story so each story can be implemented and tested independently. This subspec has no new entities; it pins dependencies and optionally enforces the 72-byte input contract in the central security module.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story (US1, US2) for traceability
- Every task includes exact file paths where applicable

## Path Conventions

- **Backend**: `backend/` at repo root (pyproject.toml, app/, tests/, scripts/)
- **Docker**: `docker/backend.Dockerfile`, `compose.yml` at repo root
- **Subspec docs**: `specs/006-own-auth-authorization/subspecs/passlib-bcrypt-compat/`

---

## Phase 1: Setup (Context and Traceability)

**Purpose**: Confirm target paths and all call sites of the security module so no caller is missed.

- [x] T001 Verify backend layout per plan.md: confirm backend/pyproject.toml, backend/app/core/security.py, backend/app/db/init_db.py exist; note that auth_service and seed are the primary callers of hash/verify
- [x] T002 [P] Document call sites: list every file that imports or calls hash_password or verify_password (backend/app/db/init_db.py, backend/app/services/auth_service.py, and any test that uses them) in a short comment or in subspec docs so implementers can verify 72-byte handling and tests cover all paths

---

## Phase 2: Foundational (Dependency Pins — Blocks All User Stories)

**Purpose**: Pin passlib and bcrypt to compatible versions so application startup and seed succeed. No user story work can begin until this phase is complete.

**Checkpoint**: After Phase 2, `uv sync` in backend uses pinned versions; Docker build will use the same lockfile.

- [x] T003 Pin passlib[bcrypt]==1.7.4 and add bcrypt==4.0.1 in backend/pyproject.toml per specs/006-own-auth-authorization/subspecs/passlib-bcrypt-compat/contracts/dependency-pins.md (change `passlib[bcrypt]>=1.7.4` to `passlib[bcrypt]==1.7.4` and add `bcrypt==4.0.1` to the dependencies list)
- [x] T004 Regenerate backend/uv.lock by running `uv lock` from the backend/ directory; commit the updated backend/uv.lock so Docker build (docker/backend.Dockerfile) and CI use the same versions
- [x] T005 [P] Verify the seed password used in backend/app/db/init_db.py (e.g. "SystemPass1!") is at most 72 bytes when encoded as UTF-8; add a short comment or assertion in init_db.py if desired to document this invariant

---

## Phase 3: User Story 1 — Docker Stack Starts and Seed Completes (Priority: P1) — MVP

**Goal**: Running `docker compose up --build` results in the backend starting and application startup (including seed) completing without errors; login with seeded System Admin credentials succeeds.

**Independent Test**: Run `docker compose up --build`; backend container reaches a started/listening state with no application startup errors; then POST /api/v1/auth/login with seeded credentials returns 200 and tokens.

### Implementation for User Story 1

- [x] T006 [US1] Confirm docker/backend.Dockerfile uses `uv sync` (or equivalent) so that the copied backend/uv.lock is used during build; ensure backend/pyproject.toml and backend/uv.lock are both copied (context is backend/ or repo root per Dockerfile) so pinned versions are installed
- [x] T007 [US1] Add or extend a test or script that verifies application startup and seed complete: e.g. in backend/tests/ add a test that runs the app lifespan (or invokes the seed path from init_db) and asserts no exception and System Admin user exists with non-null password_hash, or extend backend/scripts/validate_auth_quickstart.py to be runnable after docker compose up to validate login
- [x] T008 [US1] Execute manual verification: from repo root run `docker compose up --build`, confirm backend logs show no "Application startup failed" or traceback and seed completes; then run `curl -s -X POST http://localhost:8000/api/v1/auth/login -H "Content-Type: application/json" -d "{\"email\":\"system@system.local\",\"password\":\"SystemPass1!\"}"` and confirm HTTP 200 and JSON with access_token and refresh_token per specs/006-own-auth-authorization/subspecs/passlib-bcrypt-compat/quickstart.md

**Checkpoint**: User Story 1 is complete when Docker stack starts, seed runs, and login with seeded creds succeeds.

---

## Phase 4: User Story 2 — Password Hashing Reliable Across Environments (Priority: P1)

**Goal**: Password hashing and verification work consistently in all environments (local, Docker, CI); 72-byte limit is enforced or documented so no opaque library error occurs.

**Independent Test**: In the same runtime as Docker (Python 3.12), run a test that (1) hashes a password, (2) verifies it, (3) runs or mocks seed that hashes the System Admin password; all steps complete without exceptions. Optionally test 72-byte boundary.

### Implementation for User Story 2

- [x] T009 [US2] In backend/app/core/security.py enforce the 72-byte UTF-8 limit for plaintext in hash_password and verify_password per specs/006-own-auth-authorization/subspecs/passlib-bcrypt-compat/contracts/security-module-input.md: before calling _pwd_context.hash or _pwd_context.verify, check that len(plain_password.encode("utf-8")) <= 72; if over, raise ValueError("Password must be at most 72 bytes (UTF-8)") (or implement documented truncation and document in docstring); ensure the underlying bcrypt library never receives input longer than 72 bytes
- [x] T010 [P] [US2] Add unit tests for the security module in backend/tests/core/test_security.py (create file if missing): test hash_password returns a non-empty string different from plaintext; test verify_password(plain, hash_password(plain)) is True; test verify_password(wrong_plain, hash) is False; test verify_password(plain, None) is False; test that a password longer than 72 bytes UTF-8 raises ValueError (or matches truncation behavior) when passed to hash_password
- [x] T011 [US2] Add or extend a test that runs the seed path (e.g. import and call the seed function from backend/app/db/init_db.py in a test with a test DB or mock) and asserts the System Admin user has a non-null password_hash after seed, in backend/tests/db/ or backend/tests/ as appropriate
- [x] T012 [US2] Run the full backend test suite from backend/ with `uv run pytest tests/ -v` and fix any failing or compatibility-related tests; ensure no passlib/bcrypt AttributeError or ValueError in test output

**Checkpoint**: User Story 2 is complete when hash/verify have explicit 72-byte handling, unit tests pass, and seed is covered by tests; full test suite passes.

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Validate the full quickstart and update docs if anything changed.

- [x] T013 [P] Execute all steps in specs/006-own-auth-authorization/subspecs/passlib-bcrypt-compat/quickstart.md (apply fix, docker compose up --build, login with seeded creds, optional pytest); fix any step that fails or document environment-specific notes
- [x] T014 [P] If the seeded email/password or verification steps differ from quickstart.md, update specs/006-own-auth-authorization/subspecs/passlib-bcrypt-compat/quickstart.md so it matches the actual backend and parent 006 credentials; ensure "Failure mode (before fix)" section remains accurate

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 — BLOCKS all user stories. T003 and T004 must complete so that US1 and US2 run against pinned deps.
- **Phase 3 (US1)**: Depends on Phase 2. T006–T008 require pinned deps and lockfile.
- **Phase 4 (US2)**: Depends on Phase 2. T009–T012 can overlap with US1 (e.g. T010 parallel to T007) but 72-byte enforcement (T009) and tests (T010–T012) depend on Phase 2.
- **Phase 5 (Polish)**: Depends on Phase 3 and Phase 4 being complete.

### User Story Dependencies

- **US1 (P1)**: No dependency on US2. Can be completed right after Phase 2 (pins + lockfile + Docker + manual verification).
- **US2 (P1)**: No dependency on US1. Security module changes and tests can be done in parallel with US1 after Phase 2.

### Within Each User Story

- US1: T006 (Dockerfile/lock usage) → T007 (test/script) → T008 (manual run).
- US2: T009 (security.py 72-byte enforcement) first; then T010 (unit tests), T011 (seed test), T012 (full suite) can be ordered as needed.

### Parallel Opportunities

- Phase 1: T002 [P] can run in parallel with T001.
- Phase 2: T005 [P] can run in parallel with T003–T004 (after T003, T004 must run before Docker build).
- Phase 3: T006 and T007 can be done in either order; T008 is last (manual).
- Phase 4: T010 [P] can run in parallel with T011 after T009; T012 runs after T010 and T011.
- Phase 5: T013 and T014 [P] can run in parallel once US1 and US2 are done.

---

## Parallel Example: User Story 2

```text
After T009 (72-byte enforcement in security.py) is done:
- T010: Add backend/tests/core/test_security.py (unit tests for hash/verify and 72-byte)
- T011: Add or extend seed test in backend/tests/db/ or backend/tests/
Then T012: Run uv run pytest tests/ -v and fix any failures.
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001–T002).
2. Complete Phase 2: Foundational (T003–T005) — pin deps, regenerate lockfile, verify seed password length.
3. Complete Phase 3: User Story 1 (T006–T008) — confirm Docker uses lockfile, add/extend startup/seed verification, run docker compose up and login.
4. **STOP and VALIDATE**: Docker stack starts, seed completes, login with seeded creds returns 200 and tokens.
5. Optionally run Phase 4 (US2) for 72-byte contract and tests, then Phase 5.

### Incremental Delivery

1. Phase 1 + Phase 2 → Foundation ready (pinned stack, lockfile).
2. Phase 3 (US1) → Test independently → Docker and login verified (MVP).
3. Phase 4 (US2) → 72-byte handling and tests → Full test suite passes.
4. Phase 5 → Quickstart and docs validated.

### Task Summary

| Phase   | Task IDs | Count |
|---------|----------|-------|
| Setup   | T001–T002 | 2 |
| Foundational | T003–T005 | 3 |
| US1     | T006–T008 | 3 |
| US2     | T009–T012 | 4 |
| Polish  | T013–T014 | 2 |
| **Total** | **T001–T014** | **14** |

### Format Validation

- All tasks use the checklist format: `- [ ] [TaskID] [P?] [Story?] Description with file path`.
- [P] used for T002, T005, T010, T013, T014.
- [US1] used for T006, T007, T008; [US2] for T009, T010, T011, T012.
- Setup and Foundational have no story label; Polish has no story label.
- Every implementation task includes the relevant file path(s).
