# Quickstart: 002-db-migrations-auth-audit

**Feature**: CMMS User Management — Data Layer  
**Prerequisites**: Phase 1 (001-foundation-scaffold) complete; Docker Compose with backend and PostgreSQL.

## 1. Environment

- Copy `.env.example` to `.env` if not already done.
- Ensure `DATABASE_URL` is set (e.g. `postgresql+asyncpg://user:pass@host:5432/dbname` for app; Alembic may use same URL or a sync variant per migration setup).
- Start the stack: `docker compose up --build` (or equivalent). Backend will run migrations then seed on startup; if migrations fail, the backend process exits.

## 2. Verify schema and seed

- **Migrations**: After backend starts, all User Management tables exist (tenants, users, user_groups, roles, module_permissions, tenant_users, user_group_users, group_roles, role_module_permissions, audit_log). Use a DB client or `docker compose exec backend alembic current`.
- **Seed**: One bootstrap tenant, one System Admin role, one User Group, one System Admin user (mapped to tenant and group), and a minimal set of MODULE_PERMISSIONS. Re-running the app (or calling init_db) must not cause duplicate-key errors.
- **Readiness**: `curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/ready` → 200 when DB is up. Stop PostgreSQL or break connectivity and repeat → 503.

## 3. Run migrations manually (optional)

- Create a new migration: `docker compose exec backend alembic revision --autogenerate -m "description"`.
- Apply: `docker compose exec backend alembic upgrade head`.
- Roll back one revision: `docker compose exec backend alembic downgrade -1`. Verify no broken state.

## 4. Run tests

- From repo root: `cd backend && uv run pytest tests/ -v` (or via Docker: `docker compose exec backend uv run pytest tests/ -v`). Backend tests must use isolated DB fixtures and async where applicable.

## 5. Key paths

- Models: `backend/app/models/`
- Repositories: `backend/app/db/repositories/`
- Session: `backend/app/db/session.py`
- Seed: `backend/app/db/init_db.py`
- Migrations: `backend/alembic/versions/`
- Health (ready): `backend/app/api/health.py`
