# Compose Services Contract (003)

**Feature**: Docker Compose build fix and Adminer  
**Date**: 2026-03-06

This feature does not add or change API endpoints. It adds one new Compose service and fixes the frontend build. The following service contract is for operators and developers.

## Adminer (database admin UI)

| Property | Value |
|----------|--------|
| Service name | `adminer` |
| Image | `adminer` (official, latest or pinned tag) |
| Container port | 8080 |
| Host binding | `127.0.0.1:${ADMINER_PORT:-8080}:8080` (localhost only) |
| URL | `http://127.0.0.1:8080` (or `http://127.0.0.1:${ADMINER_PORT}` if set) |
| Depends on | `postgres` |
| Login | System: PostgreSQL; Server: `postgres`; Username/Password/Database: same as backend (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`) |

No programmatic API contract; the UI is human-operated only.
