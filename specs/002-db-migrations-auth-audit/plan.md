# Implementation Plan: CMMS User Management — Data Layer (Schema, ORM, Repositories, Seed)

**Branch**: `002-db-migrations-auth-audit` | **Date**: 2026-03-06 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/002-db-migrations-auth-audit/spec.md`. Data layer only: versioned schema (Alembic), ORM + enums, async session, repositories, idempotent seed (System Admin role + user via group + minimal MODULE_PERMISSIONS), readiness with real DB check (503 when unreachable). No login or business APIs.

## Summary

Implement the persistence layer for the CMMS User Management module per the Logical Data Model (LDM) and FRD: (1) Alembic migrations creating all tables (TENANTS through AUDIT_LOG) with correct constraints and indexes, including case-insensitive uniqueness for tenant name/code and partial unique index on users.okta_user_id; (2) SQLModel/SQLAlchemy table models and Python enums for ActionType and EntityName; (3) async engine and injectable session in `backend/app/db/session.py`, migrations and seed on startup (migrations first; exit on migration failure); (4) repository layer in `backend/app/db/repositories/` for Tenant, User, UserGroup, Role, ModulePermission and mapping tables; (5) idempotent init_db in `backend/app/db/init_db.py` creating one System Admin role, one System Admin user (mapped through a group), and a minimal set of MODULE_PERMISSIONS; (6) GET /ready performing a real DB check and returning 503 when the database is unreachable.

## Technical Context

**Language/Version**: Python 3.12+ (per constitution and project)  
**Primary Dependencies**: FastAPI, SQLModel, Pydantic v2, SQLAlchemy 2.x (async), Alembic, asyncpg, uv  
**Storage**: PostgreSQL 16+; AsyncEngine + AsyncSession; migrations via Alembic (async-capable)  
**Testing**: Pytest, pytest-asyncio; tests under `backend/tests/` mirroring `backend/app/`; isolated DB fixtures  
**Target Platform**: Linux (CI, containers), Windows (Docker Desktop for local)  
**Project Type**: Web service (backend API); this feature is backend-only (data layer)  
**Performance Goals**: Not specified for this phase; readiness and startup must complete in reasonable time  
**Constraints**: Migrations must be reversible; no breaking changes to existing columns; seed idempotent; backend exits if migrations fail  
**Scale/Scope**: Single schema; tables and indexes per LDM; one bootstrap tenant/role/user/group and minimal permissions at seed

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| **I** Layered separation, API → Service → Repository | Pass | No new API or service logic; repositories only. DB layer in `backend/app/db/` and `backend/app/models/`. |
| **II** Backend / frontend separation | Pass | Backend-only feature; no frontend changes. |
| **III** Async-first backend | Pass | AsyncEngine + asyncpg + AsyncSession in `session.py`; all DB access async. |
| **IV** Type safety | Pass | SQLModel/Pydantic models; full type annotations. |
| **V** Folder structure | Pass | Models in `backend/app/models/`; repositories in `backend/app/db/repositories/`; db engine/session in `backend/app/db/session.py`; init_db in `backend/app/db/init_db.py`; Alembic under `backend/alembic/`. |
| **VI** No monoliths / loose coupling | Pass | Repositories use injectable session; no business logic in repos. |
| **VII** Docker & reproducibility | Pass | No change to Docker contract; migrations/seed run inside backend container on startup. |
| **VIII** Security & config | Pass | DATABASE_URL and secrets via env; no secrets in code. PasswordHash nullable per spec; never in audit OldValue/NewValue. |
| **IX** Testing discipline | Pass | New tests in `backend/tests/` mirroring app (e.g. `tests/db/repositories/`); async tests; isolated DB. |
| **X** Backend data layer | Pass | SQLModel table models in `models/`; one file per entity; Alembic migrations; init_db only in `init_db.py`; session in `session.py`. |
| **XI** Code quality & docs | Pass | Type annotations; docstrings; audit doc forbids PasswordHash in OldValue/NewValue. |
| **XII** SOC 2 | Pass | Audit log table and enums in place; actual audit write in Phase 3–4. Health/ready for availability. |
| **XIII** SpecKit alignment | Pass | Plan implements spec; path conventions match Principle V. |

No violations. Complexity Tracking table left empty.

**Post–Phase 1 design**: Constitution Check re-evaluated after data-model.md, contracts/, and quickstart.md. All principles still satisfied; no structural or security deviations introduced.

## Project Structure

### Documentation (this feature)

```text
specs/002-db-migrations-auth-audit/
├── plan.md              # This file
├── research.md          # Phase 0
├── data-model.md        # Phase 1 — entities, fields, enums
├── quickstart.md        # Phase 1 — run migrations, seed, verify ready
├── contracts/           # health-api.md updated for GET /ready
└── tasks.md             # Created by /speckit.tasks
```

### Source Code (repository root)

```text
backend/
├── alembic/
│   ├── env.py           # Async-aware; use metadata from models
│   ├── script.py.mako
│   └── versions/
│       └── *.py         # One migration per logical step (order: tenants → users → … → audit_log)
├── app/
│   ├── api/
│   │   └── health.py    # GET /ready: DB check; 200 ok, 503 if DB unreachable
│   ├── core/
│   │   └── config.py    # Add DATABASE_URL (required)
│   ├── db/
│   │   ├── __init__.py
│   │   ├── session.py   # AsyncEngine, async_session_factory, get_session (dependency)
│   │   ├── init_db.py   # idempotent seed: System Admin role + user via group + MODULE_PERMISSIONS
│   │   └── repositories/
│   │       ├── __init__.py
│   │       ├── tenant.py
│   │       ├── user.py
│   │       ├── user_group.py
│   │       ├── role.py
│   │       ├── module_permission.py
│   │       ├── tenant_user.py
│   │       ├── user_group_user.py
│   │       ├── group_role.py
│   │       └── role_module_permission.py
│   ├── models/
│   │   ├── __init__.py   # Re-export all table models and enums
│   │   ├── tenant.py
│   │   ├── user.py
│   │   ├── user_group.py
│   │   ├── role.py
│   │   ├── module_permission.py
│   │   ├── tenant_user.py
│   │   ├── user_group_user.py
│   │   ├── group_role.py
│   │   ├── role_module_permission.py
│   │   ├── audit_log.py
│   │   └── enums.py     # ActionType, EntityName
│   ├── main.py          # Lifespan: run migrations then init_db; exit on migration failure
│   └── ...
├── tests/
│   ├── db/
│   │   └── repositories/
│   │       └── ...      # Tests for repos (async, isolated DB)
│   └── ...
└── pyproject.toml       # Add asyncpg, sqlalchemy[asyncio], alembic
```

**Structure decision**: Backend-only. Models and repositories follow constitution Principle V. Alembic lives under `backend/alembic/`. No new top-level folders.

## Complexity Tracking

No constitution violations. Table not used.
