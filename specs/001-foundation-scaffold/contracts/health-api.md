# Contract: Backend Health API

**Feature**: 001-foundation-scaffold  
**Phase 1 scope**: Liveness and readiness only; no other API surface.

## Base URL

- Local (Docker): `http://localhost:8000` (or as set in compose)
- API prefix: Versioned routes under `/api/v1/`; health endpoints may be mounted at root for simplicity (e.g. `/health`, `/ready`) or under `/api/v1/` per team choice. Plan assumes root-level `/health` and `/ready` for maximum compatibility with orchestrators and load balancers.

## Endpoints

### GET /health (Liveness)

**Purpose**: Indicate that the process is running. No dependency checks.

| Aspect   | Requirement |
|----------|-------------|
| Method   | GET |
| Path     | `/health` |
| Response | 200 OK |
| Body     | Optional JSON, e.g. `{"status": "ok"}`. No required fields. |
| DB       | Must not depend on database. |

**Example**

```http
GET /health HTTP/1.1
Host: localhost:8000
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"status": "ok"}
```

---

### GET /ready (Readiness)

**Purpose**: Indicate that the service is ready to accept traffic. In Phase 1, may always return 200 (stub) or skip DB check.

| Aspect   | Requirement |
|----------|-------------|
| Method   | GET |
| Path     | `/ready` |
| Response | 200 OK in Phase 1 (readiness may be stubbed or not check DB) |
| Body     | Optional JSON. No required fields. |
| DB       | In Phase 1, MUST NOT require database to be up; stub or omit DB check. |

**Example**

```http
GET /ready HTTP/1.1
Host: localhost:8000
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"status": "ready"}
```

---

## OpenAPI

When the backend exposes OpenAPI (e.g. `/docs`, `/openapi.json`), these endpoints MUST be included so they are part of the authoritative API contract. In Phase 1, no other API endpoints are required.

## Versioning

Health endpoints are stable. Future phases may add query params or headers for debugging; response schema may gain optional fields. Breaking changes to status or status codes require an ADR and versioning strategy.
