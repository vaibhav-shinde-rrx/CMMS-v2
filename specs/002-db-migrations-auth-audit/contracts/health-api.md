# Contract: Backend Health API (002 — Readiness with DB)

**Feature**: 002-db-migrations-auth-audit  
**Scope**: GET /ready now reflects real database connectivity. GET /health unchanged.

## Base URL

- Local (Docker): `http://localhost:8000` (or as set in compose)
- Health endpoints at root: `/health`, `/ready`

## Endpoints

### GET /health (Liveness)

**Purpose**: Indicate that the process is running. No dependency checks.

| Aspect   | Requirement |
|----------|-------------|
| Method   | GET |
| Path     | `/health` |
| Response | 200 OK |
| Body     | Optional JSON, e.g. `{"status": "ok"}`. |
| DB       | Must not depend on database. |

(Unchanged from Phase 1.)

---

### GET /ready (Readiness) — Updated in 002

**Purpose**: Indicate that the service is ready to accept traffic. Readiness depends on database connectivity.

| Aspect   | Requirement |
|----------|-------------|
| Method   | GET |
| Path     | `/ready` |
| Response (DB reachable) | 200 OK |
| Response (DB unreachable) | 503 Service Unavailable |
| Body (200) | Optional JSON, e.g. `{"status": "ready"}`. |
| Body (503) | Optional JSON; must not imply success. |
| DB       | MUST perform a real check (e.g. simple query or connection check). When the database is unreachable or the check fails, MUST return 503 so orchestrators do not send traffic. |

**Example — success**

```http
GET /ready HTTP/1.1
Host: localhost:8000
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"status": "ready"}
```

**Example — database unreachable**

```http
GET /ready HTTP/1.1
Host: localhost:8000
```

```http
HTTP/1.1 503 Service Unavailable
Content-Type: application/json

{"status": "not_ready", "detail": "Database unavailable"}
```

(Exact detail message is implementation-defined; status code 503 is required.)

## OpenAPI

Health endpoints MUST be included in OpenAPI. In 002, GET /ready is documented with responses 200 and 503.

## Versioning

Health contract is stable. This update extends readiness behavior (Phase 1 stub → real DB check and 503). No breaking change to clients that only check for 200 vs non-200.
