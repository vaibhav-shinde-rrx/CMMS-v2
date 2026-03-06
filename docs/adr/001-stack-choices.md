# ADR-001: Stack choices

**Status**: Accepted  
**Date**: 2026-03-06

## Context

Phase 1 foundation scaffold requires choosing backend framework, frontend framework, database, and containerization approach.

## Decision

- **Backend**: FastAPI (async-first, OpenAPI), Python 3.12+, Pydantic v2, uv for dependency management.
- **Frontend**: React 18+, TypeScript (strict), Vite, Tailwind CSS, shadcn/ui, TanStack Router, TanStack Query.
- **Database**: PostgreSQL 16+ (service in compose; backend does not require DB in Phase 1).
- **Containers**: Docker Compose; multi-stage Dockerfiles for backend (uv) and frontend (build then nginx).

## Rationale

Aligned with project constitution (`.specify/memory/constitution.md`). Enables one-command local stack, versioned API, health endpoints, and CI (lint, type check, test, Docker build).

## Consequences

- Backend and frontend are independently buildable and testable.
- Docker Desktop on Windows is the primary local environment.
- Stack can start without database for Phase 1 (readiness stubbed).
