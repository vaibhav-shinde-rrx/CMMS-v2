# Quickstart: Docker and Dependencies Alignment (subspec)

**Feature**: Docker and Dependencies Alignment  
**Parent**: [003-docker-build-adminer](../../spec.md)  
**Prerequisites**: Repository with `docker/frontend.Dockerfile` updated to 3-stage and Node 20.19-alpine; `frontend/package-lock.json` generated with Node >=20.19.

## 1. Node version for local lock file

- The frontend Docker image uses **Node 20.19** (or higher) to satisfy dependency engine requirements. To regenerate the lock file locally, use Node >=20.19 (e.g. `nvm use 20` if 20.19+, or install Node 20.19+).
- Run from repo root: `cd frontend && npm install` then commit `package-lock.json` if it changed.

## 2. Build the frontend image

```bash
docker compose build frontend
```

- The build must complete without npm EBADENGINE or "Unsupported engine" warnings.
- Install stage runs `npm ci`; build stage runs `npm run build`; serve stage copies dist to nginx.

## 3. Run the full stack

```bash
docker compose up --build
```

- Backend, frontend, postgres, and Adminer should start. Frontend is served on port 80 by default (or as mapped in compose/override).
- Port mappings are defined in main `compose.yml`; an optional `compose.override.yml` can override ports (e.g. for Windows). If the backend fails to start (e.g. uvicorn not in PATH), apply the [docker-runtime-fixes](../../subspecs/docker-runtime-fixes/spec.md) subspec.

## 4. Verify no regressions

- Open backend (e.g. http://localhost:8000/health), frontend (http://localhost:80 or overridden port), and Adminer (http://127.0.0.1:8080).
- If you run lint/type-check locally, they should still pass.

## 5. Key paths

| Item | Location |
|------|----------|
| Frontend Dockerfile | `docker/frontend.Dockerfile` (3-stage; Node 20.19-alpine) |
| Lock file | `frontend/package-lock.json` (generate with Node >=20.19) |
| Compose | `compose.yml` (ports in main); `compose.override.yml` (optional overrides) |
