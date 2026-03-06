# Quick Start: Phase 1 — Foundation Scaffold

**Feature**: 001-foundation-scaffold  
**Audience**: Developers running the stack locally for the first time.

## Prerequisites

- **Git**: Repository cloned.
- **Docker Desktop**: Installed and running (Windows primary; WSL2 backend where applicable).
- **Editor/IDE**: Optional; any that can open the repo.

## Steps

### 1. Clone and enter repo

```bash
git clone <repo-url>
cd asset-management-speckit
git checkout 001-foundation-scaffold   # or your feature branch
```

### 2. Configure environment

Copy the example env file and fill in placeholders if needed (no real secrets in Phase 1):

```bash
cp .env.example .env
# Edit .env if you need to change ports or defaults; leave placeholders for secrets.
```

**Required**: `.env` must exist. If it is missing, the stack may fail with a clear message; see spec edge cases.

### 3. Start the stack

Single command to build and run backend, frontend, and PostgreSQL (and optional Adminer if configured):

```bash
docker compose up --build
```

Wait until all services report healthy/ready. Typical first run: a few minutes (image pull + build). Subsequent runs are faster (layer cache).

### 4. Verify backend

- **Liveness**: Open or curl `http://localhost:8000/health` — expect `200 OK` and optional JSON (e.g. `{"status": "ok"}`).
- **Readiness**: Open or curl `http://localhost:8000/ready` — expect `200 OK` in Phase 1 (no DB check required).
- **API docs** (if enabled): `http://localhost:8000/docs`.

### 5. Verify frontend

- Open `http://localhost:5173` (or the port configured in compose for the frontend).
- You should see the placeholder public route (landing or login placeholder).
- Navigate to the protected route stub; you should see a placeholder message (e.g. "Protected area – authentication in Phase 3") with no redirect.

### 6. Run scripts (optional)

From the repository root, run the cross-cutting scripts to confirm lint, type check, and docs build. Use the script appropriate for your OS (e.g. PowerShell on Windows, Bash in CI or Git Bash):

```bash
# Examples (adjust to actual script names)
./scripts/lint.sh        # or scripts/lint.ps1
./scripts/build-docs.sh # or scripts/build-docs.ps1
```

Backend-only (from host, without Docker):

```bash
cd backend && uv sync && uv run ruff check . && uv run mypy app/
```

Frontend-only:

```bash
cd frontend && npm ci && npm run lint && npx tsc --noEmit
```

## Ports (reference)

Documented in `compose.yml` and `.env.example`. Typical defaults:

- Backend: 8000  
- Frontend: 5173 (dev) or 80 (container serve)  
- PostgreSQL: 5432  
- Adminer (if present): 8080 or similar  

If a port is in use, change it in `.env` or `compose.override.yml` and restart.

## Troubleshooting

- **Stack won’t start**: Ensure Docker Desktop is running; check `.env` exists and required variables are set; check port conflicts.
- **Backend not responding**: Confirm backend container is up; check logs with `docker compose logs backend`.
- **Frontend blank or wrong port**: Confirm frontend container and port in compose; check browser console for errors.

For full setup and architecture, see root and backend/frontend READMEs and [spec.md](./spec.md).
