# Implementation Notes: Passlib/Bcrypt Compatibility

**Subspec**: passlib-bcrypt-compat  
**Date**: 2026-03-08

## Backend layout verified (T001)

- `backend/pyproject.toml` — dependency pins and lockfile source
- `backend/app/core/security.py` — central `hash_password` / `verify_password`
- `backend/app/db/init_db.py` — seed calls `hash_password("SystemPass1!")`
- Primary callers: init_db (seed), auth_service (login, change-password)

## Call sites of hash_password / verify_password (T002)

| File | Usage |
|------|--------|
| `backend/app/core/security.py` | Defines `hash_password`, `verify_password` |
| `backend/app/db/init_db.py` | `SYSTEM_EMAIL` and `hash_password(seed_password)` at seed (create or update System Admin); seed credentials are source of truth per spec 006. |
| `backend/app/services/auth_service.py` | `verify_password` at login; `verify_password` + `hash_password` at change-password |
| `backend/tests/services/test_auth_service.py` | Mocks `verify_password` / `hash_password` (patch `app.services.auth_service.*`) |

All production code paths that hash or verify passwords are covered by the 72-byte contract when enforced in `security.py`. Tests that need to exercise real hashing should use `app.core.security` directly (e.g. in `backend/tests/core/test_security.py`).
