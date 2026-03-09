# Quickstart: Own Authentication and Authorization (006)

**Feature**: 006-own-auth-authorization  
**Prerequisites**: Backend and PostgreSQL running (e.g. `docker compose up -d` or local Postgres + `uv run fastapi dev`).

---

## 1. Get a JWT secret key

The backend signs JWTs with `JWT_SECRET_KEY`. Generate a strong value and put it in `.env`.

**Option A — Python (recommended):**

```bash
cd backend
uv run python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the printed line (e.g. `xY7_...`) and use it as `JWT_SECRET_KEY`.

**Option B — OpenSSL (if installed):**

```bash
openssl rand -base64 32
```

Use the output as `JWT_SECRET_KEY`. In production, use a long random secret and keep it out of version control.

---

## 2. Set up `.env`

From the **repo root** (or where `compose.yml` lives):

1. Copy the example env file:

   ```bash
   copy .env.example .env
   ```
   (On Unix/macOS: `cp .env.example .env`.)

2. Edit `.env` and set at least:

   - **`JWT_SECRET_KEY`** — Paste the value from step 1 (or a long random string). Example:
     ```env
     JWT_SECRET_KEY=xY7_abc123...your-generated-key
     ```
   - **`DATABASE_URL`** — Only if you are not using Docker Compose. For local Postgres:
     ```env
     DATABASE_URL=postgresql+asyncpg://cmms:changethis@localhost:5432/cmms
     ```
     For Docker Compose, the default in `.env.example` (host `postgres`) is usually correct.

3. Optional (defaults are fine for local):

   - `JWT_ACCESS_EXPIRES_SECONDS=3600`
   - `JWT_REFRESH_EXPIRES_DAYS=7`
   - `LOCKOUT_FAILED_ATTEMPTS=5`
   - `LOCKOUT_DURATION_MINUTES=15`

---

## 3. Start PostgreSQL and backend

**With Docker Compose (recommended):**

```bash
docker compose up -d postgres
docker compose up --build backend
```

**Without Docker (local Postgres):**

1. Start PostgreSQL 16+ and create database/user to match `DATABASE_URL`.
2. From repo root:

   ```bash
   cd backend
   uv sync
   uv run fastapi dev
   ```

Backend base URL: **http://localhost:8000**  
API docs: **http://localhost:8000/docs**

---

## 4. How seed works (what runs on startup)

When the backend starts, its **lifespan** (in `backend/app/main.py`) does two things:

1. **Migrations** — Runs `alembic upgrade head` so the DB schema (users, tenants, roles, refresh_tokens, audit_log, etc.) is up to date.
2. **Seed** — Calls `backend/app/db/init_db.py` `seed(session)` once. Seed is **idempotent**: safe to run on every startup; it only creates rows that do not exist.

**What the seed creates:**

| Entity | Details |
|--------|--------|
| **System user** | Email and password from `backend/app/db/init_db.py` (`SYSTEM_EMAIL` and seed password). Current dev: `vaibhavshinderrx@gmail.com` / `SystemPass1!`. `auth_provider=LOCAL`, `is_system_user=True`. Created with a bcrypt password hash; if the user already exists but has no password, seed sets the same password. |
| **Tenant** | Code `SYSTEM`, name "System". |
| **Role** | "System Admin" for that tenant. |
| **User group** | "System Admins" for that tenant. |
| **Links** | TenantUser (user ↔ tenant), UserGroupUser (user ↔ group), GroupRole (group ↔ role). |
| **Permissions** | Module permissions (e.g. TENANT_VIEW, USER_CREATE) and RoleModulePermission linking the System Admin role to those permissions. |

So after the first successful backend startup you can log in as (source of truth: `backend/app/db/init_db.py`):

- **Email:** `vaibhavshinderrx@gmail.com`
- **Password:** `SystemPass1!`

No extra manual SQL or scripts are needed for this user; it is created/updated by seed on every start. These values are for dev/test and should be changed when actually using the system (see spec § Seed / bootstrap credentials).

---

## 5. Manual API test: login

From a terminal (PowerShell, cmd, or bash):

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"vaibhavshinderrx@gmail.com\",\"password\":\"SystemPass1!\"}"
```

(On Linux/macOS/Git Bash use `\` instead of `^` for line continuation, and single quotes for the JSON:  
`-d '{"email":"vaibhavshinderrx@gmail.com","password":"SystemPass1!"}'`.)

**Expected:** HTTP 200 and a JSON body like:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600,
  "refresh_token": "abc123..."
}
```

- Copy `access_token` for the next step.
- If you get 401, check email/password and that the backend (and seed) ran successfully. Check logs for DB errors.

---

## 6. Manual API test: GET /users/me

Set the token and call the protected endpoint (replace `YOUR_ACCESS_TOKEN` with the value from step 5):

**PowerShell:**

```powershell
$TOKEN = "YOUR_ACCESS_TOKEN"
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/me" -Headers @{ Authorization = "Bearer $TOKEN" }
```

**Bash / Git Bash / curl:**

```bash
TOKEN="YOUR_ACCESS_TOKEN"
curl -s http://localhost:8000/api/v1/users/me -H "Authorization: Bearer $TOKEN"
```

**Expected:** HTTP 200 and JSON with `user_id`, `email` (same as seed, e.g. `vaibhavshinderrx@gmail.com`), `first_name`, `last_name`, `tenant_id`, `is_system_user`, and `permissions` (list of permission keys). Without a valid token you get 401.

---

## 7. Manual API test: refresh

Use the **refresh_token** from the login response (not the access_token):

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/refresh ^
  -H "Content-Type: application/json" ^
  -d "{\"refresh_token\":\"YOUR_REFRESH_TOKEN\"}"
```

**Expected:** 200 and a new `access_token` and `refresh_token`. Using the **same** refresh_token again must return 401 (rotation).

---

## 8. Manual API test: logout

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/logout ^
  -H "Content-Type: application/json" ^
  -d "{\"refresh_token\":\"YOUR_REFRESH_TOKEN\"}" -w "\n%{http_code}"
```

**Expected:** HTTP 204 (no body). After that, that refresh_token must not work for POST /auth/refresh (401).

---

## 9. Manual API test: change password

Use a valid **access_token** (from login or refresh):

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/change-password ^
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" ^
  -H "Content-Type: application/json" ^
  -d "{\"currentPassword\":\"SystemPass1!\",\"newPassword\":\"NewSystemPass2!\"}" -w "\n%{http_code}"
```

**Expected:** 204 (or 200). Then:

- Login with `NewSystemPass2!` works.
- Old refresh tokens for that user are invalid (401 on refresh).

To restore the default for later tests:

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/change-password ^
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" ^
  -H "Content-Type: application/json" ^
  -d "{\"currentPassword\":\"NewSystemPass2!\",\"newPassword\":\"SystemPass1!\"}"
```

(Use the new access token from login with `NewSystemPass2!` if the old one has expired.)

---

## 10. Run the auth API tests

Auth tests live in `backend/tests/api/v1/test_auth.py`. They hit the real API (login, refresh, logout, GET /users/me, change-password) and require:

- **PostgreSQL** running and reachable via `DATABASE_URL`.
- **Backend** not started separately: the test client starts the app and runs its **lifespan** (migrations + seed) when you use the client as a context manager. The first test can be slow while migrations run.

From repo root:

```bash
cd backend
uv run python -m pytest tests/api/v1/test_auth.py -v
```

**Optional — automated quickstart validation (backend must be running):**

```bash
cd backend
uv run python scripts/validate_auth_quickstart.py
# Or against another host: uv run python scripts/validate_auth_quickstart.py http://localhost:8000
```

Exit 0 means login, GET /users/me, refresh, logout, and change-password all succeeded.

To run only one test:

```bash
uv run python -m pytest tests/api/v1/test_auth.py::test_login_success_returns_200_and_tokens -v
```

If the database is not available, lifespan may fail or tests may skip. Ensure `DATABASE_URL` in `.env` points to a running Postgres (same as for manual testing). To run all backend tests including health:

```bash
uv run python -m pytest tests/ -v
```

## 11. Contract reference

- Auth API: [contracts/auth-api.md](./contracts/auth-api.md)
- Data model: [data-model.md](./data-model.md)
- Spec: [spec.md](./spec.md)

## 12. Performance (SC-001)

Under normal load, p95 response time for login and token refresh should be ≤ 2 seconds. Validate manually via repeated `curl` to POST /api/v1/auth/login and POST /api/v1/auth/refresh, or run a simple benchmark script and check p95 latency.