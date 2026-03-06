# Implementation Plan: Phase 1 — Foundation Scaffold

**Branch**: `001-foundation-scaffold` | **Date**: 2026-03-06 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/001-foundation-scaffold/spec.md`

## Summary

Phase 1 establishes the foundational scaffold for the greenfield CMMS web portal: repository layout per constitution (Principle V), backend with versioned API and health endpoints (no DB), frontend with routing and placeholder routes, Docker Compose for one-command local stack, GitHub Actions CI (lint, type check, placeholder backend test, Docker build), and documentation (MkDocs, ADR-001, READMEs, scripts). All stack choices and folder structure follow `.specify/memory/constitution.md`. No domain entities or persistence in this phase.

## Technical Context

**Language/Version**: Python 3.12+ (backend), TypeScript (strict) (frontend)  
**Primary Dependencies**: FastAPI, Pydantic v2, uv (backend); React 18+, Vite, Tailwind CSS, shadcn/ui, TanStack Router, TanStack Query (frontend)  
**Storage**: None in Phase 1; PostgreSQL service defined in compose for later phases  
**Testing**: Pytest + pytest-asyncio (backend; at least one placeholder test e.g. GET /health); Playwright deferred to later phase; Ruff, mypy, ESLint, tsc, pip-audit, npm audit in CI  
**Target Platform**: Windows (Docker Desktop) for local development; Linux in CI and containers  
**Project Type**: Web application (backend API + frontend SPA)  
**Performance Goals**: Stack up within a few minutes; health endpoints responsive (no formal latency target in Phase 1)  
**Constraints**: Backend must start without database; scripts must run on Windows (PowerShell/Git Bash) and in CI; no auth or generated API client in Phase 1  
**Scale/Scope**: Single developer/reviewer workflow; scaffold only

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Principle I (Layered separation)**: Backend will have api/, schemas/, services/, db/, models/, core/; health endpoints in API layer only; no business logic in routers. ✅
- **Principle II (Backend/Frontend separation)**: Backend and frontend are independent roots; no cross-dependency. ✅
- **Principle III (Async-first)**: FastAPI and async def for routes; no DB yet so no session module in Phase 1. ✅
- **Principle IV (Type safety)**: Pydantic v2 BaseSettings for config; TypeScript strict; full type annotations. ✅
- **Principle V (Folder structure)**: Exact layout from constitution—backend/app/{api,core,db,models,schemas,services,tasks,utils}, db/repositories/; frontend/src/{client,components,contexts,hooks,lib,pages,services,utils}, tests/; root scripts/, docs/, docker/, compose files, .specify/, .github/. ✅
- **Principle VI (No monoliths)**: Health endpoints are thin; no circular service calls. ✅
- **Principle VII (Docker)**: This feature is the dedicated Infrastructure Scaffold; docker/, compose.yml, compose.override.yml introduced here; Windows Docker Desktop primary. ✅
- **Principle VIII (Security)**: Secrets via env/.env; .env.example placeholders only; no auth in Phase 1. ✅
- **Principle IX (Testing)**: backend/tests/ will mirror backend/app/; one placeholder test (e.g. health) in CI; no E2E in Phase 1. ✅
- **Principle X (Data layer)**: No models/migrations/seeding in Phase 1; deferred to Phase 2. ✅
- **Principle XI (Code quality)**: Ruff, mypy, ESLint, Prettier, MkDocs, ADR template and ADR-001. ✅
- **Principle XII (SOC 2)**: Health endpoints and structured logging in place; full audit/auth in later phases. ✅
- **Principle XIII (SpecKit alignment)**: Spec is technology-agnostic; plan documents "how" and justifies stack from constitution. ✅
- **Phase 0 constraints**: Scope limited to scaffold, health, routing shell, Docker, CI, docs; no domain logic, no optional infra, no third-party SaaS. ✅

**Post–Phase 1 design**: No violations introduced. Complexity Tracking table left empty.

## Project Structure

### Documentation (this feature)

```text
specs/001-foundation-scaffold/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output (no domain entities)
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (health API)
├── checklists/
│   └── requirements.md
└── tasks.md             # Phase 2 output (/speckit.tasks)
```

### Source Code (repository root)

Per constitution Principle V; all directories with placeholders or __init__.py so structure is visible.

```text
/
├── backend/
│   ├── app/
│   │   ├── api/              # v1 router, health routes
│   │   ├── core/             # config, settings (Pydantic BaseSettings)
│   │   ├── db/               # placeholder; no session/DB in Phase 1
│   │   │   └── repositories/
│   │   ├── models/           # placeholder
│   │   ├── schemas/          # placeholder or minimal health response
│   │   ├── services/         # placeholder
│   │   ├── tasks/            # placeholder
│   │   └── utils/            # placeholder
│   ├── alembic/              # placeholder or minimal (no migrations in Phase 1)
│   ├── tests/                # mirror of app/; at least tests/api/ or tests/core/ with health test
│   └── pyproject.toml        # uv, FastAPI, pydantic, pytest, pytest-asyncio, ruff, mypy
├── frontend/
│   ├── src/
│   │   ├── client/           # placeholder (generated in later phase)
│   │   ├── components/       # placeholder + layout shell
│   │   ├── contexts/         # placeholder
│   │   ├── hooks/            # placeholder
│   │   ├── lib/              # utils, Tailwind/shadcn config
│   │   ├── pages/            # public placeholder route + protected route stub
│   │   ├── services/         # placeholder
│   │   └── utils/            # placeholder
│   ├── tests/                # Playwright placeholder or empty (E2E later)
│   └── package.json          # React, Vite, TypeScript, Tailwind, shadcn, TanStack Router/Query
├── scripts/                  # generate-client.sh/.ps1, test.sh, lint.sh, build-docs.sh (.ps1 where needed)
├── docs/                     # MkDocs output; mkdocs.yml
├── docs/adr/                 # ADR template + 001-stack-choices.md
├── docker/
│   ├── backend.Dockerfile    # multi-stage, uv
│   └── frontend.Dockerfile   # multi-stage, build then nginx serve
├── compose.yml               # backend, frontend, postgres; optional adminer
├── compose.override.yml      # volume mounts, debug ports
├── .env.example              # all required vars, placeholders only
├── .specify/
└── .github/
    └── workflows/            # CI: backend job, frontend job, Docker build
```

**Structure Decision**: Web application (backend + frontend) per constitution. Backend uses `backend/app/` (not `backend/src/`) and frontend uses `frontend/src/` as prescribed. Tests under `backend/tests/` mirror `backend/app/` per Principle IX.

## Complexity Tracking

No constitution violations. Table intentionally empty.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|--------------------------------------|
| —         | —          | —                                    |
