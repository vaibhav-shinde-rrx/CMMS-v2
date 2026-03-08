# Compose Startup Contract (004)

**Feature**: Docker stack reliable startup  
**Date**: 2026-03-06

This contract extends the Compose services defined in 001/003. It defines startup order, override rules, and operator expectations. Service names and base ports remain as in 003.

## Startup order

| Service   | Depends on | Condition           |
|-----------|------------|---------------------|
| postgres  | —          | —                   |
| backend   | postgres   | service_started     |
| frontend  | backend    | service_started (or service_healthy if backend has healthcheck) |
| adminer   | postgres   | —                   |

Backend MUST retry migration/connect for a bounded time (e.g. 30–60 s) when Postgres is not yet ready, then exit non-zero.

## Ports and reachability

| Service   | Host port(s)        | Contract |
|-----------|----------------------|----------|
| backend   | 8000                 | GET /health returns 200 when ready. |
| frontend  | Host: `${FRONTEND_PORT:-8081}` (default 8081; on Windows port 80 often reserved). Container: 80. Override may use 5173. | Serves app or static build.        |
| postgres  | (internal)            | Used by backend and adminer.       |
| adminer   | 127.0.0.1:8080       | Per 003. Login: Server `postgres`, Username = `POSTGRES_USER` (default cmms), Password = `POSTGRES_PASSWORD`, Database = `POSTGRES_DB` (default cmms). Do not use user `postgres`. |

Stack is considered reachable when backend health and frontend are available within 5 minutes of `docker compose up --build`.

## Override volume rule (compose.override.yml)

- **MUST NOT** mount over the full backend root (e.g. `./backend:/app`). That overwrites the container’s built `.venv` and causes "uvicorn not found".
- **MUST** mount only application code if mounting for hot reload, e.g. `./backend/app:/app/app`, so the container keeps `/app/.venv` from the image.

## Environment

- Backend uses `env_file: .env` and Compose sets `DATABASE_URL` for the backend service so the DB host is always `postgres` when running in Docker (credentials from `POSTGRES_*` in `.env`). Copy `.env.example` to `.env` before first run.
- `DATABASE_URL` may contain URL-encoded characters (e.g. `%40` for `@`). The migration config MUST escape `%` as `%%` when setting `sqlalchemy.url` (see `backend/alembic/env.py`).

## Identifying which service failed

Documentation MUST describe how to see which service failed when startup fails, e.g.:

- Compose output (which container exited).
- `docker compose ps` and container exit codes.
- `docker compose logs <service>` for that service’s logs.
