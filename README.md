# CMMS Web Portal

Greenfield CMMS (Computerized Maintenance Management System) web portal. Phase 1 provides the foundational scaffold: backend health API, frontend shell, Docker Compose, and CI.

## Prerequisites

- **Docker Desktop** (Windows primary)
- Git

## Quick start

1. Clone the repository and `cd` into it.
2. (Optional) Copy `.env.example` to `.env` to set `POSTGRES_PASSWORD` etc.; Compose uses defaults if `.env` is missing.
3. **Start the stack in the background** (so containers keep running after you close the terminal):
   ```bash
   docker compose up -d --build
   ```
4. Check that services are running: `docker compose ps -a`. All should show "Up" or "running". If `backend` is "Exited", run `docker compose logs backend` to see why.
5. Within about 5 minutes, the stack should be up:
   - Backend: http://localhost:8000 — Health: http://localhost:8000/health and http://localhost:8000/ready — API docs: http://localhost:8000/docs
   - Frontend: http://localhost:8081 (or set `FRONTEND_PORT` in `.env`; override may use 5173 — see `compose.override.yml`). On Windows, port 80 is often reserved, so the default host port is 8081.
   - Adminer (DB UI): http://127.0.0.1:8080 — **Server:** `postgres`, **Username:** `cmms` (or your `POSTGRES_USER`), **Password:** your `POSTGRES_PASSWORD` (default `changethis`), **Database:** `cmms` (or your `POSTGRES_DB`).

See [Quickstart (Docker stack)](specs/004-docker-stack-startup/quickstart.md) for more detail. For step-by-step verification, see [Manual Testing Guide](specs/004-docker-stack-startup/MANUAL-TESTING-GUIDE.md).

### Override rule (local dev with hot reload)

If you use `compose.override.yml` to mount code for hot reload:

- **Do not** mount the full backend directory over `/app` (e.g. avoid `./backend:/app`). That overwrites the container’s virtual environment and causes "uvicorn not found".
- **Do** mount only app code, e.g. `./backend/app:/app/app`, so the container keeps its built `.venv` and uvicorn stays on PATH.

### If startup fails

To see which service failed:

1. Check the `docker compose` output for the container that exited.
2. Run `docker compose ps` and note which service has a non-zero exit code.
3. Inspect logs: `docker compose logs <service>` (e.g. `docker compose logs backend`).

Fix the failing service (env, port conflict, or dependency) and run `docker compose up --build` again.

**Containers "Created" but nothing runs?** Use **detached mode** so they keep running: `docker compose up -d --build`. Then run `docker compose ps -a` to see status (all should be "Up"). If `backend` is "Exited", run `docker compose logs backend` to see the error (e.g. DB connection). The backend gets `DATABASE_URL` with host `postgres` from Compose; Postgres is waited on until healthy before the backend starts.

## Scripts

From repository root (PowerShell or Bash):

| Script | Description |
|--------|-------------|
| `./scripts/lint.sh` or `scripts/lint.ps1` | Backend (Ruff) + frontend (ESLint) |
| `./scripts/test.sh` or `scripts/test.ps1` | Backend pytest |
| `./scripts/build-docs.sh` or `scripts/build-docs.ps1` | Build MkDocs to `docs/site/` |
| `./scripts/generate-client.sh` or `scripts/generate-client.ps1` | API client (placeholder until OpenAPI) |

## Backend (without Docker)

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

## Frontend (without Docker)

```bash
cd frontend
npm install
npm run dev
```

## Ports

- Backend: 8000  
- Frontend (dev): 5173; (container): 80  
- PostgreSQL: 5432  

See `.env.example` and `compose.yml` for overrides.

## Branch protection

CI must pass and at least one approval is required before merge to `main`. See `.github/workflows/` and repository settings.

## Documentation

- [Quickstart](specs/001-foundation-scaffold/quickstart.md)
- [ADR index](docs/adr/index.md)
- [Constitution](.specify/memory/constitution.md)
