# Phase 1 — Foundation: Scaffold, Docker, Health & CI

**Feature:** Full project scaffold (backend + frontend structure per constitution), Docker Compose stack, FastAPI with versioned API and health/readiness endpoints, and CI/documentation baseline. No database or auth yet — single `docker compose up --build` brings the stack up on Windows with Docker Desktop.

**Dependencies:** None (greenfield). You will add the constitution at `.specify/memory/constitution.md` before or during this spec.

**Output artifacts:** `.specify/specs/001-foundation/spec.md`, `plan.md`, `tasks.md`.

**Reference:** Constitution (Principle V structure, Phase 0 constraints). FRD/Logical Data Model not required for this phase.

---

## Input reference

| Step    | FRD | Data model | Constitution | Design system | Figma | Other |
|---------|-----|------------|--------------|---------------|-------|-------|
| Specify | No  | No         | **Yes**      | No            | No    | —     |
| Clarify | No  | No         | Yes          | No            | No    | **Spec** |
| Plan    | No  | No         | **Yes**      | No            | No    | **Spec** |
| Tasks   | No  | No         | Optional     | No            | No    | **Spec**, **Plan** |
| Implement | No | No         | No           | No            | No    | **Tasks**, **Spec** |

---

## Step 1: Specify

**Command:** `/speckit.specify`  
**When:** First spec. Ensure `.specify/memory/constitution.md` exists (you add it).

**Prompt to paste:**

> /speckit.specify
>
> I am building a greenfield CMMS web portal. This is Phase 1 — the foundational scaffold everything else will build on. The constitution is at `.specify/memory/constitution.md` — please read it and ensure this specification aligns with all principles and Phase 0 constraints.
>
> ### What I'm Building
>
> **1. Project structure**  
> Repository layout per constitution Principle V: `backend/`, `frontend/`, prescribed subdirectories, root `scripts/`. Every folder has a minimal placeholder or `__init__.py` so the structure is visible and navigable.
>
> **2. Backend foundation**  
> FastAPI app with versioned router `/api/v1/`. Python managed with `uv`; `pyproject.toml` with core dependencies pinned. Pydantic v2 `BaseSettings` for config (env and `.env`). No database or ORM yet — only health endpoints: `GET /health` (liveness) and `GET /ready` (readiness; may check a stub or skip DB until Phase 2). Structured JSON logging from the start.
>
> **3. Frontend scaffold**  
> React 18+ with Vite and TypeScript (strict). Tailwind CSS; shadcn/ui installed. TanStack Router and TanStack Query. Placeholder public route (e.g. landing or login placeholder) and a protected route stub. No real auth or API client yet — just routing and layout shell.
>
> **4. Docker & local run**  
> `docker/backend.Dockerfile` (multi-stage, `uv`). `docker/frontend.Dockerfile` (multi-stage, nginx serve). `compose.yml`: backend, frontend, postgres (for later phases), optional adminer. `compose.override.yml`: volume mounts for hot reload, debug ports. `.env.example` with all required variables (no real secrets). Single `docker compose up --build` brings the stack up on Windows with Docker Desktop. Backend does not require DB to start (ready can succeed without DB or defer DB check to Phase 2).
>
> **5. CI (GitHub Actions)**  
> Workflow on push/PR to main. Jobs: backend (uv, Ruff lint/format, mypy, pytest placeholder or skip until Phase 2, pip-audit); frontend (install, ESLint, tsc --noEmit, npm audit); Docker build. Branch protection: CI pass + 1 approval before merge.
>
> **6. Documentation & scripts**  
> MkDocs config with mkdocstrings; `scripts/build-docs.sh`. `docs/adr/` with ADR template; first ADR documenting stack choice (FastAPI, React, PostgreSQL, Docker). Scripts: `generate-client.sh`/`.ps1`, `test.sh`, `lint.sh`, `build-docs.sh` — runnable in CI and on Windows (PowerShell/Git Bash). Root and backend/frontend READMEs with setup and quick start.
>
> ### User Stories
>
> - **As a developer**, I clone the repo, copy `.env.example` to `.env`, run `docker compose up --build`, and have backend + frontend running locally within a few minutes.
> - **As a developer**, I see a clear folder structure and can run lint/test/build-docs scripts locally and in CI.
> - **As a reviewer**, CI runs on PRs and blocks merge if lint, type check, or Docker build fails.
>
> ### Success Criteria
>
> - [ ] Repository structure matches constitution; all prescribed dirs present with placeholders.
> - [ ] `docker compose up --build` brings up backend, frontend, postgres (and optional adminer) on Windows.
> - [ ] `GET /health` and `GET /ready` respond; backend starts without requiring DB (or ready is stubbed).
> - [ ] Frontend builds and serves; placeholder route and protected stub exist.
> - [ ] CI: backend lint/format/mypy, frontend lint/tsc, Docker build; workflow passes.
> - [ ] Scripts run in CI and on Windows; MkDocs builds; ADR-001 exists.
>
> ### Out of Scope
>
> - Database models, migrations, or ORM (Phase 2).
> - Authentication or JWT (Phase 3).
> - Domain entities beyond project layout (Phase 4+).
> - Production deployment or cloud config.

---

## Steps 2–7 (summary)

- **Clarify:** After specify if structure or CI scope is unclear; Constitution + Spec.
- **Plan:** Constitution + Spec; order: structure → backend app → frontend scaffold → Docker → CI → scripts/docs.
- **Tasks:** Spec + Plan; one logical group per area.
- **Implement:** Tasks + Spec; verify `docker compose up --build` and CI.

---

## Verification

- [ ] Repo structure per constitution; placeholders in place.
- [ ] `docker compose up --build` succeeds; `/health` and `/ready` return 200 (or ready stubbed).
- [ ] Frontend serves with placeholder and protected route stub.
- [ ] CI runs and passes; scripts execute on Windows and in CI.
- [ ] MkDocs builds; ADR-001 documents stack.
