# Manual Testing Guide

Use this guide to test the full stack with Docker Compose and to verify database migrations (from spec 002 and the current setup).

---

## 1. Prerequisites

- **Docker Desktop** running (Windows or Mac).
- **Git**: repository cloned, and (optional) `frontend/package-lock.json` committed after spec 003 changes.
- **.env**: Copy `.env.example` to `.env` and keep the defaults or set:
  - `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` (used by backend and Adminer).
  - `DATABASE_URL=postgresql+asyncpg://cmms:changethis@postgres:5432/cmms` (or match your POSTGRES_* values).
  - `ADMINER_PORT=8080` (optional; default 8080).

---

## 2. Build and Start the Stack (Spec 003)

From the **repository root**:

```powershell
docker compose up --build
```

**What to check:**

- All four services build: **backend**, **frontend**, **postgres**, **adminer**.
- **Frontend** build completes without errors like `EUSAGE` or "package.json and package-lock.json are in sync". If you see that, ensure `frontend/package-lock.json` was regenerated with `npm install` in the `frontend/` folder and committed (spec 003).
- All services start; backend may log that it ran migrations and seed.

**Leave this terminal running** (or run `docker compose up -d --build` to run in the background).

---

## 3. Quick Health Checks

In a **new terminal** (or browser):

| What | How |
|------|-----|
| Backend liveness | Open **http://localhost:8000/health** → expect `{"status":"ok"}`. |
| Backend readiness (DB up) | Open **http://localhost:8000/ready** → expect `{"status":"ready"}` (200). If DB is down, you get 503. |
| API docs | Open **http://localhost:8000/docs**. |
| Frontend (served by nginx) | Open **http://localhost:80** (or the port mapped in Compose for frontend). |
| Adminer (DB admin UI) | Open **http://127.0.0.1:8080** (or your `ADMINER_PORT`). |

---

## 4. Test Adminer (Database UI) – Spec 003

1. In the browser go to **http://127.0.0.1:8080**.
2. Log in with the same credentials as the backend (from your `.env`):
   - **System**: PostgreSQL  
   - **Server**: `postgres`  
   - **Username**: value of `POSTGRES_USER` (e.g. `cmms`)  
   - **Password**: value of `POSTGRES_PASSWORD`  
   - **Database**: value of `POSTGRES_DB` (e.g. `cmms`)  
3. Click **Login**.
4. You should see the database and tables (e.g. from spec 002: `users`, `tenants`, `user_groups`, `roles`, `module_permissions`, `tenant_users`, `user_group_users`, `group_roles`, `role_module_permissions`, `audit_log`).

This confirms Adminer is on the same PostgreSQL instance as the backend and that migrations have created the schema.

---

## 5. Test Database Migrations (Spec 002)

Migrations run automatically when the backend starts (lifespan runs `alembic upgrade head` then seed).

**Option A – Via Adminer (above)**  
- After logging in, check that all expected tables exist and have columns as in spec 002 (e.g. `users`, `tenants`, `audit_log`, etc.).

**Option B – Via command line**

```powershell
# List current migration revision
docker compose exec backend alembic current

# Run any pending migrations (usually already run at startup)
docker compose exec backend alembic upgrade head
```

**Option C – Downgrade and re-upgrade (sanity check)**

```powershell
# Go back one revision
docker compose exec backend alembic downgrade -1

# Check state
docker compose exec backend alembic current

# Bring back to latest
docker compose exec backend alembic upgrade head
```

After `upgrade head`, the backend and Adminer should again see the full schema; seed data (e.g. bootstrap tenant, System Admin user/role) is re-applied on the next backend startup.

---

## 6. Backend Tests (No Docker)

From repo root:

```powershell
cd backend
uv run pytest tests/ -v
```

- Expect **health API tests** to pass.
- **DB repository test** may be **skipped** if PostgreSQL is not reachable from the host (e.g. only inside Docker). To run it against the same DB as Docker, set `DATABASE_URL` in `.env` to point at the running Postgres (e.g. `localhost` and port mapped from Compose) and run pytest again.

---

## 7. Frontend Lint (Optional)

```powershell
cd frontend
npm run lint
```

If ESLint reports errors under `dist/`, add `dist/` to your ESLint ignore (e.g. in `eslint.config.js` or `.eslintignore`) so the build output is not linted.

---

## 8. One-Page Checklist

- [ ] `docker compose up --build` completes without frontend build errors.
- [ ] Backend: http://localhost:8000/health → 200, http://localhost:8000/ready → 200 when DB is up.
- [ ] Adminer: http://127.0.0.1:8080 → login with POSTGRES_* → see database and tables.
- [ ] `docker compose exec backend alembic current` shows the latest revision.
- [ ] (Optional) `cd backend && uv run pytest tests/ -v` passes (or skips only the DB integration test when DB is not reachable from host).

---

For more detail on this feature, see **SPEC-003-SUMMARY.md** in the repo root.
