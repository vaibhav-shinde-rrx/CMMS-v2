# Research: 004 Docker Stack Reliable Startup

**Feature**: Docker stack reliable startup  
**Date**: 2026-03-06

## 1. Alembic ConfigParser and percent in DATABASE_URL

**Decision**: Escape every `%` as `%%` in the URL before calling `config.set_main_option("sqlalchemy.url", ...)` in `backend/alembic/env.py`. ConfigParser treats `%` as the start of interpolation (`%(var)s`); URL-encoded passwords (e.g. `pass%40123` for `pass@123`) cause `ValueError: invalid interpolation syntax`. Storing `%%` makes ConfigParser emit a literal `%` when the URL is read back.

**Rationale**: Minimal, one-line change; no dependency on URL parsing libraries; works for any percent-encoded segment in the URL.

**Alternatives considered**: (a) Use a different config source for the URL (e.g. read from env only in env.py) — rejected to keep single source (app settings). (b) Replace only `%40` etc. — rejected because other percent codes (e.g. `%25`) would still break; escaping all `%` is correct and safe.

**Status**: Already implemented in current `backend/alembic/env.py` (lines 21–22). Plan requires verifying it remains and is covered by tests/docs.

---

## 2. Compose depends_on: service_started vs service_healthy

**Decision**: Backend MUST use `depends_on: postgres: condition: service_started`. Frontend MUST use `depends_on: backend`; use `condition: service_started` as minimum. Optionally add a backend `healthcheck` in compose and `condition: service_healthy` for frontend→backend to reduce frontend starting before backend is listening.

**Rationale**: `service_started` only waits for the container to start, not for the process to be ready. Postgres and backend can still be starting when the next service starts. Adding backend retry (see below) compensates for postgres not being ready. A backend healthcheck (e.g. GET /health) plus `service_healthy` for frontend improves order guarantees without changing application code beyond what the spec allows.

**Alternatives considered**: (a) Rely only on retry in backend — accepted as minimum; (b) Use `service_healthy` for postgres — Compose supports `postgres` image healthcheck; can be added in compose for stricter ordering if desired; not required by spec.

**Status**: compose.yml already has backend→postgres with `condition: service_started` and frontend→backend (no condition). Plan: keep as-is or add backend healthcheck + frontend `condition: service_healthy` in compose.

---

## 3. Backend startup retry when Postgres is not ready

**Decision**: In FastAPI lifespan, before running `alembic upgrade head`, retry connecting or running migrations with backoff for a bounded time (e.g. 30–60 seconds). Use a simple loop: attempt migration (or a minimal DB connect); on failure, sleep with exponential or linear backoff; after max duration, exit with non-zero.

**Rationale**: `depends_on: condition: service_started` does not guarantee Postgres is accepting connections. Retrying in the backend avoids flaky restarts and keeps implementation in one place (lifespan).

**Alternatives considered**: (a) External wait script (e.g. wait-for-it) — adds another artifact and layer. (b) Compose healthcheck on postgres and backend depends_on postgres with service_healthy — possible but requires postgres healthcheck in compose; retry in app is still useful for cold start. (c) Infinite retry — rejected; spec requires bounded time then fail.

**Implementation note**: Current lifespan runs `subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"])` once. Change: wrap in a loop with retry count or deadline (e.g. 5 attempts with 2–10 s backoff, or 60 s total); on success, proceed to seed; on final failure, sys.exit(1).

**Status**: To be implemented in `backend/app/main.py` lifespan.
