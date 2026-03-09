# Quickstart: Verify Passlib/Bcrypt Compatibility Fix (Subspec)

**Subspec**: passlib-bcrypt-compat  
**Date**: 2026-03-08

## Prerequisites

- Docker and Docker Compose (e.g. Docker Desktop on Windows).
- `.env` (or environment) with `DATABASE_URL` and `JWT_SECRET_KEY` set (see parent 006 quickstart).

## 1. Apply the fix

- Ensure backend pins: `passlib[bcrypt]==1.7.4`, `bcrypt==4.0.1` in `backend/pyproject.toml`.
- Run `uv lock` in `backend/` and commit `uv.lock` if changed.
- Optionally add 72-byte handling in `backend/app/core/security.py` per [contracts/security-module-input.md](./contracts/security-module-input.md).

## 2. Build and start

From repo root:

```bash
docker compose up --build
```

**Expected**: Backend service starts; no "Application startup failed" or traceback in logs. Migrations and seed run; you see a "Started server" or "Uvicorn running" message.

## 3. Verify seed and login

- **Seed**: System Admin user exists with a stored password hash (email and password from parent 006 / `backend/app/db/init_db.py`; current dev: `vaibhavshinderrx@gmail.com` / `SystemPass1!`).
- **Login**: From host or another container:

  ```bash
  curl -s -X POST http://localhost:8000/api/v1/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email":"vaibhavshinderrx@gmail.com","password":"SystemPass1!"}'
  ```

  **Expected**: HTTP 200 and JSON with `access_token`, `refresh_token`, `token_type`, `expires_in`.

## 4. Optional: Run backend tests

From repo root or backend directory:

```bash
cd backend
uv run python -m pytest tests/ -v
```

**Expected**: All tests pass, including any that exercise the security module (hash/verify) or seed. No compatibility-related failures.

## 5. Failure mode (before fix)

If the fix is not applied, you may see in backend logs:

- `AttributeError: module 'bcrypt' has no attribute '__about__'`
- `ValueError: password cannot be longer than 72 bytes, truncate manually if necessary`
- `Application startup failed. Exiting.`

After the fix, these must not occur during normal startup and seed.

## Manual testing

For step-by-step manual verification (build, login, tests, edge cases), see [MANUAL-TESTING-GUIDE.md](./MANUAL-TESTING-GUIDE.md).
