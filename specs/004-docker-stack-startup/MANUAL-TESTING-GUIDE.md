# Manual Testing Guide: 004 Docker Stack Reliable Startup

Use this guide to verify the implementation after running the tasks. All steps assume you are at the **repository root** unless stated otherwise.

---

## Prerequisites

- Docker Desktop running (Windows or Mac/Linux).
- No other process using ports 8000, 80 (or 5173 if override), 8080, or 5432.

---

## 1. One-command full stack startup (User Story 1 / SC-001, SC-004)

**Goal**: `docker compose up --build` brings up the stack; backend health and frontend are reachable within 5 minutes.

### Steps

1. **Prepare env**
   - Copy `.env.example` to `.env` if you have not already.
   - Ensure `DATABASE_URL` points at Postgres (e.g. `postgresql+asyncpg://cmms:changethis@postgres:5432/cmms` when using compose).

2. **Start without override (or with override that does not mount over backend root)**
   - Option A: Temporarily rename or move `compose.override.yml` so it is not used (e.g. `compose.override.yml.bak`).
   - Option B: Keep `compose.override.yml` as-is (it already mounts only `./backend/app:/app/app`).
   - Run:
     ```bash
     docker compose up --build
     ```
   - Wait until all services are “healthy” or “running” (frontend may wait for backend healthcheck). Allow up to **5 minutes** for first build.

3. **Verify backend**
   - Open http://localhost:8000/health (or the port shown in compose).
   - Expect HTTP 200 and a JSON body (e.g. `{"status":"ok"}` or similar).

4. **Verify frontend**
   - Open http://localhost:80 (or http://localhost:5173 if override maps 5173:80).
   - Expect the frontend UI to load.

5. **Stop**
   - `Ctrl+C` in the terminal running `docker compose up`, or in another terminal: `docker compose down`.

**Pass criteria**: Backend health returns 200 and frontend is reachable within 5 minutes.

---

## 2. DATABASE_URL with percent (User Story 1 / SC-003)

**Goal**: Backend starts and runs migrations when the password contains `@` (e.g. URL-encoded as `%40`).

### Steps

1. In `.env`, set a password that contains `@` and use URL encoding in `DATABASE_URL`, e.g.:
   - Password: `pass@123` → in URL use `pass%40123`.
   - Example: `DATABASE_URL=postgresql+asyncpg://cmms:pass%40123@postgres:5432/cmms`
   - Ensure Postgres container uses the same password (e.g. `POSTGRES_PASSWORD=pass@123`).

2. Run:
   ```bash
   docker compose up --build
   ```
   (Backend will connect to Postgres and run migrations.)

3. Check backend logs: no `ValueError: invalid interpolation syntax` or ConfigParser error.

4. Open http://localhost:8000/health — expect 200.

**Pass criteria**: Backend starts and serves; no ConfigParser/interpolation error.

---

## 3. Override with app-only mount and hot reload (User Story 2 / SC-002)

**Goal**: With `compose.override.yml` mounting only `./backend/app:/app/app`, backend starts and hot reload works.

### Steps

1. Ensure `compose.override.yml` exists and backend section has only:
   ```yaml
   volumes:
     - ./backend/app:/app/app
   ```
   (No `./backend:/app`.)

2. Run:
   ```bash
   docker compose up --build
   ```
   Wait until backend and frontend are up.

3. **Verify backend still serves**
   - Open http://localhost:8000/health — expect 200.
   - (This confirms uvicorn is from the image’s venv, not overwritten by a full backend mount.)

4. **Verify hot reload**
   - Edit a file under `backend/app/` (e.g. add a log line in `backend/app/main.py` or any router).
   - Save the file.
   - Within a few seconds, backend logs should show reload (e.g. “Reloading…” or similar).
   - Hit http://localhost:8000/health again — still 200.

**Pass criteria**: Backend serves with override; editing `backend/app` triggers reload without rebuilding the image.

---

## 4. Documentation (User Story 3 / SC-005)

**Goal**: Docs describe one-command startup, override rule, and how to identify which service failed.

### Steps

1. **README**
   - Open `README.md`.
   - Confirm:
     - “Copy `.env.example` to `.env` before first run” (or equivalent).
     - “docker compose up --build” and “within about 5 minutes”.
     - “Override rule” section: do not mount `./backend:/app`; use `./backend/app:/app/app`.
     - “If startup fails”: compose output, `docker compose ps`, `docker compose logs <service>`.

2. **Quickstart**
   - Open `specs/004-docker-stack-startup/quickstart.md`.
   - Confirm same topics: one-command startup, override rule, if startup fails.

**Pass criteria**: Both README and quickstart state the above.

---

## 5. Identifying which service failed (FR-009)

**Goal**: When startup fails, you can identify the failing service from docs.

### Steps

1. Simulate a failure (e.g. set an invalid `DATABASE_URL` in `.env` or stop Postgres after backend started).
2. Run `docker compose up --build` and let it fail.
3. Follow the “If startup fails” steps in the README:
   - Check compose output for the exited container.
   - Run `docker compose ps` and note exit codes.
   - Run `docker compose logs backend` (or the failing service).
4. Confirm you can identify which service failed and why (e.g. connection refused, bad env).

**Pass criteria**: Docs and commands allow you to identify the failing service and reason.

---

## 6. Full quickstart run (Polish / T017)

**Goal**: Follow the quickstart end-to-end and confirm behavior matches docs.

### Steps

1. From repo root, follow `specs/004-docker-stack-startup/quickstart.md` from top to bottom:
   - Copy `.env.example` to `.env`.
   - Run `docker compose up --build`.
   - Verify backend health and frontend within 5 minutes.
   - Test override rule (if using override) and “if startup fails” steps.
2. Confirm every step in the quickstart works and matches the document.

**Pass criteria**: Quickstart is accurate and all steps succeed.

---

## Checklist summary

| # | Test | Pass? |
|---|------|--------|
| 1 | One-command startup (health + frontend within 5 min) | ☐ |
| 2 | DATABASE_URL with % (e.g. %40) — no ConfigParser error | ☐ |
| 3 | Override app-only mount + hot reload | ☐ |
| 4 | Docs: one-command, override rule, if startup fails | ☐ |
| 5 | Identify failing service (compose ps, logs) | ☐ |
| 6 | Full quickstart run | ☐ |

---

## Troubleshooting

- **“uvicorn not found”**: You are likely mounting `./backend:/app` somewhere. Use only `./backend/app:/app/app` in overrides.
- **Containers created but not running (all show stopped in Docker Desktop)**: Usually the backend exits on startup (migration or config). Run `docker compose logs backend` to see the error. Ensure `.env` exists (copy from `.env.example`). In Docker, `DATABASE_URL` must use host **`postgres`** (not `localhost`); `compose.yml` sets this for the backend service. Use `docker compose up -d --build` to run in background, then `docker compose logs -f backend` until it is healthy.
- **ConfigParser / invalid interpolation**: Ensure `backend/alembic/env.py` sets `db_url = settings.database_url.replace("%", "%%")` before `config.set_main_option("sqlalchemy.url", db_url)`.
- **Backend exits before Postgres is ready**: Backend retries migrations for up to ~60 s and has `restart: on-failure`. If it still fails, check `docker compose logs postgres` and ensure `DATABASE_URL` in Docker uses host `postgres`.
- **Frontend never starts**: Backend must pass healthcheck so frontend (with `condition: service_healthy`) can start. Backend has a 90 s `start_period` for first-run migrations. Check `docker compose logs backend` and http://localhost:8000/health.
