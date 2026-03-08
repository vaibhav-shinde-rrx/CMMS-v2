# Quickstart: 003-docker-build-adminer

**Feature**: Docker Compose build fix and Adminer  
**Prerequisites**: Repository with updated `frontend/package-lock.json` and Compose including the Adminer service.

## 1. Environment

- Copy `.env.example` to `.env` and set values as needed.
- Ensure `DATABASE_URL` is set for the backend (e.g. `postgresql+asyncpg://user:pass@postgres:5432/dbname`).
- Optional: set `ADMINER_PORT` (default 8080) if you want a different host port for the database admin UI.

## 2. Build and start the stack

```bash
docker compose up --build
```

- All images (backend, frontend, postgres, adminer) should build and start.
- The frontend build must complete without dependency mismatch errors (`npm ci` must succeed).

## 3. Verify frontend build

- After the build, the frontend service should be running (serving the built app on port 80 by default).
- If the build failed with `EUSAGE` or "package.json and package-lock.json are in sync", ensure the committed `frontend/package-lock.json` was generated with `npm install` in the frontend directory (Node 20 recommended).

## 4. Use the database admin UI (Adminer)

- With the stack running, open in a browser: **http://127.0.0.1:8080** (or `http://127.0.0.1:${ADMINER_PORT}` if you set it).
- Log in with the same credentials as the backend:
  - **System**: PostgreSQL
  - **Server**: `postgres`
  - **Username**: value of `POSTGRES_USER` (e.g. `cmms`)
  - **Password**: value of `POSTGRES_PASSWORD`
  - **Database**: value of `POSTGRES_DB` (e.g. `cmms`)
- The admin UI is bound to localhost only and is not exposed on other network interfaces.

## 5. Key paths and commands

| Item | Location or command |
|------|----------------------|
| Frontend lock file | `frontend/package-lock.json` (regenerate with `cd frontend && npm install`) |
| Frontend Dockerfile | `docker/frontend.Dockerfile` (Node 20.18 LTS pinned; generate lock file with Node 20) |
| Compose file | `compose.yml` (Adminer service and port binding) |
| Backend | http://localhost:8000 |
| Frontend (served) | http://localhost:80 (or as mapped in Compose) |
| Adminer | http://127.0.0.1:8080 |
