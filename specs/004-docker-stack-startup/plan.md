# Implementation Plan: Docker Stack Reliable Startup

**Branch**: `004-docker-stack-startup` | **Date**: 2026-03-06 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/004-docker-stack-startup/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Ensure `docker compose up --build` reliably starts the full stack (backend, frontend, postgres, adminer) within 5 minutes. Key changes: (1) Keep override volume mounts to app-only (e.g. `./backend/app:/app/app`) so the container retains its built `.venv` and uvicorn remains on PATH; (2) Escape `%` in DATABASE_URL when setting `sqlalchemy.url` in `backend/alembic/env.py` so URL-encoded passwords do not trigger ConfigParser interpolation; (3) Add backend startup retry with backoff (e.g. 30–60 s) when Postgres is not yet ready; (4) Enforce compose `depends_on` (backend→postgres, frontend→backend) and optional backend healthcheck for frontend `condition: service_healthy`; (5) Document one-command startup, override mount rule, and how to identify which service failed.

## Technical Context

**Language/Version**: Python 3.12 (backend), Node 20 LTS (frontend build), shell/compose for Docker  
**Primary Dependencies**: FastAPI, uvicorn, uv + pyproject.toml (backend); Vite, npm (frontend); Docker Compose, PostgreSQL 16, Adminer  
**Storage**: PostgreSQL (existing); no schema changes in this feature  
**Testing**: Manual/E2E for stack startup (e.g. GET /health, frontend reachable within 5 min); existing pytest/Playwright unchanged  
**Target Platform**: Docker Desktop on Windows (primary local); Linux containers (CI/images)  
**Project Type**: Web application (backend + frontend + DB + tooling)  
**Performance Goals**: Stack reachable within 5 minutes from `docker compose up --build`  
**Constraints**: No requirements.txt; backend remains uv + pyproject.toml only; changes limited to Dockerfiles, compose, docs, and minimal app startup (env.py escaping, lifespan retry)  
**Scale/Scope**: Local dev and CI; four services (backend, frontend, postgres, adminer)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status |
|-----------|-------------|--------|
| **VII. Docker & Build Reproducibility** | `docker compose up --build` brings up fully functional stack; Dockerfiles build on clean machine; no SSL bypass; layer order (deps then code); compose service names/ports documented | ✅ Plan complies: compose and overrides define startup order and mounts; no new services; docs updated |
| **V. Folder Structure** | docker/, compose.yml, compose.override.yml at repo root; backend/app/, alembic/ | ✅ No new folders; only updates to existing compose and backend startup |
| **VIII. Security & Configuration** | Secrets via env; .env.example placeholders only | ✅ env_file: .env and docs for copy .env.example to .env |
| **X. Backend Data Layer** | Migrations via Alembic; env.py uses app config | ✅ env.py percent-escaping preserves correct URL for migrations |

No violations. Complexity Tracking table left empty.

## Project Structure

### Documentation (this feature)

```text
specs/004-docker-stack-startup/
├── plan.md              # This file
├── research.md          # Phase 0
├── data-model.md        # Phase 1 (N/A — stack topology only)
├── quickstart.md        # Phase 1
├── contracts/           # Phase 1 (compose-services, optional Dockerfile contracts)
└── tasks.md             # Phase 2 (/speckit.tasks)
```

### Source Code (repository root)

No new application modules. Touched paths:

```text
backend/
├── alembic/env.py        # Percent-escaping for sqlalchemy.url (already present; verify/retain)
├── app/main.py          # Lifespan: add retry with backoff before alembic upgrade
└── (no other app changes)

compose.yml              # depends_on: backend→postgres (already present); frontend→backend (already present); optional healthcheck for backend
compose.override.yml     # Already correct: ./backend/app:/app/app only; document rule
docker/
├── backend.Dockerfile   # No change unless needed for healthcheck or PATH
└── frontend.Dockerfile  # No change unless 003 alignment regressed

docs/ or README or specs/.../quickstart.md   # One-command startup; .env copy; override mount rule; how to identify failing service
```

**Structure Decision**: Existing backend/frontend/docker/compose layout per 001/003; this feature only adjusts startup behavior, compose dependencies, and documentation.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| (none) | — | — |
