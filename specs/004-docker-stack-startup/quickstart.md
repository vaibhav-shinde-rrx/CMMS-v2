# Quickstart: 004 Docker Stack Reliable Startup

**Feature**: Docker stack reliable startup  
**Date**: 2026-03-06

## One-command startup

1. **Copy env**: From repo root, copy `.env.example` to `.env` and set any required values (e.g. `DATABASE_URL`, `POSTGRES_PASSWORD`).
2. **Build and run**:  
   `docker compose up --build`
3. **Verify**: Within 5 minutes, backend health and frontend should be reachable:
   - Backend: `http://localhost:8000/health` (or the port mapped in compose).
   - Frontend: `http://localhost:8081` (default; set `FRONTEND_PORT` in `.env` if needed; or override port e.g. 5173). On Windows, port 80 is often reserved, so the default is 8081.
   - Adminer: `http://127.0.0.1:8080` — Server: `postgres`, Username: `cmms` (or `POSTGRES_USER`), Password: your `POSTGRES_PASSWORD` (default `changethis`), Database: `cmms` (or `POSTGRES_DB`).

## Override rule (local dev)

If you use `compose.override.yml` to mount code for hot reload:

- **Do not** mount the full backend directory over `/app` (e.g. avoid `./backend:/app`). That overwrites the container’s virtual environment and leads to "uvicorn not found".
- **Do** mount only the app code, e.g. `./backend/app:/app/app`, so the container keeps its built `.venv` and uvicorn stays on PATH.

## If startup fails

To see which service failed:

1. Check compose output for the container that exited.
2. Run `docker compose ps` and note exit codes.
3. Inspect logs: `docker compose logs <service>` (e.g. `backend`, `frontend`, `postgres`).

Fix the failing service (env, port conflict, or dependency) and run `docker compose up --build` again.

## Containers created but not running

If Compose reports "Created" and "Attaching" but in Docker Desktop all containers show as stopped:

1. **Ensure `.env` exists** (copy from `.env.example`). Compose needs it for `env_file`; backend needs `POSTGRES_*` (and optionally `DATABASE_URL`). In Docker, `compose.yml` sets `DATABASE_URL` to use host `postgres` automatically.
2. **Check why the backend exited**: `docker compose logs backend`. Common causes:
   - Migrations failed (e.g. could not connect to Postgres → wrong or missing `DATABASE_URL`; in Docker the host must be `postgres`, not `localhost`).
   - Missing or invalid `.env` (create from `.env.example`).
3. **Run in detached mode** so the stack keeps running after you close the terminal: `docker compose up -d --build`, then `docker compose logs -f backend` to watch backend until healthy.
4. After fixing, run `docker compose up --build` again (or `docker compose up -d --build` for background).
