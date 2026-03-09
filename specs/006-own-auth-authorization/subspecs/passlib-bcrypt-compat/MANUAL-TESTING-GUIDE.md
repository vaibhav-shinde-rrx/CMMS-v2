# Manual Testing Guide: Passlib/Bcrypt Compatibility (Subspec)

**Subspec**: passlib-bcrypt-compat  
**Date**: 2026-03-08

Use this guide to verify the passlib/bcrypt fix end-to-end without relying only on automated tests.

---

## Prerequisites

- **Docker Desktop** (or Docker Engine + Compose) running on your machine.
- **Repo root** has `.env` or environment variables set for the backend (see parent 006 or project README):
  - `DATABASE_URL` — PostgreSQL connection string (e.g. `postgresql+asyncpg://user:pass@host:5432/dbname` or the value used by Compose).
  - `JWT_SECRET_KEY` — Secret for signing JWTs (required for auth endpoints).
- Optional: **curl** or **PowerShell Invoke-RestMethod** for HTTP calls; or use the provided Python script.

---

## 1. Build and Start the Stack

From the **repository root**:

```powershell
docker compose up --build
```

**What to check**

- Build completes without errors (backend image uses `uv sync` and installs from `backend/uv.lock`).
- Backend container starts and logs show:
  - No `Application startup failed`
  - No traceback containing `bcrypt`, `__about__`, or `password cannot be longer than 72 bytes`
  - A line like `Uvicorn running on http://0.0.0.0:8000` or `Application startup complete`
- If you use a DB visible in logs (e.g. migrations), migrations and seed run without error.

**Failure (before fix)**  
You would see one of:

- `AttributeError: module 'bcrypt' has no attribute '__about__'`
- `ValueError: password cannot be longer than 72 bytes, truncate manually if necessary`
- `Application startup failed. Exiting.`

---

## 2. Login with Seeded System Admin

The seed creates a System Admin user; email and password are in `backend/app/db/init_db.py` (current dev: `vaibhavshinderrx@gmail.com` / `SystemPass1!`).

### Option A: curl (Git Bash / WSL / Linux)

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"vaibhavshinderrx@gmail.com","password":"SystemPass1!"}'
```

### Option B: PowerShell

```powershell
$body = @{ email = "vaibhavshinderrx@gmail.com"; password = "SystemPass1!" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/login" -Method Post -Body $body -ContentType "application/json"
```

### Option C: Auth quickstart script (from repo root or backend)

```powershell
cd backend
uv run python scripts/validate_auth_quickstart.py http://localhost:8000
```

**Expected**

- **HTTP 200** and JSON containing:
  - `access_token` (JWT string)
  - `refresh_token`
  - `token_type` (e.g. `"bearer"`)
  - `expires_in`
- No 401/500 and no error message about credentials or hashing.

---

## 3. Optional: GET /users/me

Confirm the token works:

```powershell
# Replace YOUR_ACCESS_TOKEN with the access_token from step 2
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/me" -Headers @{ Authorization = "Bearer YOUR_ACCESS_TOKEN" }
```

**Expected**: HTTP 200 and JSON with `email`, `permissions`, etc.

---

## 4. Run Backend Unit Tests (Local)

From the **backend** directory, with the same Python/uv environment that Docker uses (Python 3.12 recommended):

```powershell
cd backend
uv run python -m pytest tests/ -v
```

**What to check**

- All tests pass, especially:
  - `tests/core/test_security.py` — hash/verify and 72-byte boundary
  - `tests/services/test_auth_service.py` — auth flows (mocked hash/verify)
- No failures due to passlib or bcrypt (no `AttributeError` or `ValueError` from the hashing library).
- If PostgreSQL is not available, `tests/db/test_init_db.py` and `tests/db/repositories/test_tenant_repository.py` may be skipped; that is acceptable for this subspec.

---

## 5. Edge Case: 72-Byte Limit (Optional)

To confirm the security module rejects over-length passwords with a clear error:

```powershell
cd backend
uv run python -c "
from app.core.security import hash_password
try:
    hash_password('a' * 73)
except ValueError as e:
    print('OK: got expected error:', e)
"
```

**Expected**: Message like `Password must be at most 72 bytes (UTF-8)`.

---

## Summary Checklist

| Step | Action | Pass criteria |
|------|--------|----------------|
| 1 | `docker compose up --build` | Backend starts; no startup/traceback errors |
| 2 | POST /api/v1/auth/login with seed credentials (see init_db; e.g. `vaibhavshinderrx@gmail.com` / `SystemPass1!`) | 200 + access_token, refresh_token |
| 3 | (Optional) GET /users/me with token | 200 + user payload |
| 4 | `uv run python -m pytest tests/ -v` | All tests pass (DB tests may skip if no DB) |
| 5 | (Optional) 73-byte password in hash_password | ValueError with “at most 72 bytes” |

If all steps pass, the passlib/bcrypt compatibility fix is verified for Docker startup, seed, login, and the 72-byte contract.
