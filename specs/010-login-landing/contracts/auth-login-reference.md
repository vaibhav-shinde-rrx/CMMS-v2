# Contract Reference: Auth Login (010)

**Feature**: 010-login-landing  
**Purpose**: This feature does not define new API contracts. It consumes the existing auth login endpoint. This document references the authoritative contract.

## Dependency

- **Auth API (006)**: [specs/006-own-auth-authorization/contracts/auth-api.md](../../006-own-auth-authorization/contracts/auth-api.md)

## Endpoint used by the login page

| Method | Path                     | Request body           | Success (200) response                         | Error (401) |
|--------|--------------------------|------------------------|------------------------------------------------|-------------|
| POST   | `/api/v1/auth/login`     | `{ "email": string, "password": string }` | `access_token`, `token_type` ("bearer"), `expires_in`, optional `refresh_token` | Generic message; body e.g. `{ "errorCode": "AUTH_INVALID_CREDENTIALS", "message": "Invalid email or password." }` |

## Frontend obligations

- Send credentials as JSON to POST /api/v1/auth/login (via generated client or `@/client/auth` which calls the same base path).
- On success: store `access_token` and `refresh_token` (when present) per existing auth context; set Bearer token for subsequent requests; redirect to `/platform`.
- On error: show a generic message; do not reveal whether email or password was wrong.
- Do not log or display credentials or tokens.

## No new APIs

This feature does not add or change any backend endpoints. 007 user-management-api contracts (tenants, users, groups, roles, permissions, audit-logs) and [contract-updates.md](../../007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md) are out of scope for the login page; they are referenced only for project context.
