# Research: Phase 1 — Foundation Scaffold

**Feature**: 001-foundation-scaffold  
**Date**: 2026-03-06

All technical choices for this feature are prescribed by the project constitution (`.specify/memory/constitution.md`) and the feature spec. No open "NEEDS CLARIFICATION" items remained after spec clarification. This document records the rationale and alternatives for the stack and patterns used in the plan.

---

## 1. Backend framework and runtime

**Decision**: Python 3.12+ with FastAPI; dependency and run managed by `uv`.

**Rationale**: Constitution Stack & Deployment Reference mandates FastAPI (async-first, OpenAPI auto-generation), Python 3.12+, and `uv` with lock file. Async-first aligns with Principle III.

**Alternatives considered**: Not evaluated; constitution is authoritative.

---

## 2. Backend configuration and health

**Decision**: Pydantic v2 `BaseSettings` for config (env + optional `.env`); GET `/health` (liveness) and GET `/ready` (readiness); readiness may succeed without DB in Phase 1 (stub or skip).

**Rationale**: Principle IV requires validated config at startup; Principle XII requires health endpoints. Spec FR-006/FR-007 and edge cases require backend to start without database.

**Alternatives considered**: Skipping `/ready` until Phase 2—rejected because SOC 2 and operability expect both endpoints from day one; stubbing readiness satisfies both.

---

## 3. Backend logging

**Decision**: Structured JSON logging from startup.

**Rationale**: FR-008 and Principle XII (audit/observability); establishes pattern before domain logic.

**Alternatives considered**: Plain text logging—rejected; constitution and SOC 2 alignment require structured logs.

---

## 4. Frontend stack

**Decision**: React 18+, TypeScript (strict), Vite, Tailwind CSS, shadcn/ui, TanStack Router, TanStack Query.

**Rationale**: Constitution Stack & Deployment Reference and Principle V; design system (`.specify/memory/design-system.md`) governs visual design.

**Alternatives considered**: Not evaluated; constitution is authoritative.

---

## 5. Frontend routes (Phase 1)

**Decision**: One placeholder public route (landing or login—implementer's choice); one protected route stub that shows a placeholder message (e.g. "Protected area – authentication in Phase 3") with no redirect.

**Rationale**: Spec clarification Session 2026-03-06; FR-012.

**Alternatives considered**: Redirect from protected to public—rejected per clarification (explicit "no redirect").

---

## 6. Docker and Compose

**Decision**: Multi-stage Dockerfiles for backend (uv) and frontend (build then nginx serve); compose.yml with backend, frontend, postgres; optional Adminer; compose.override.yml for volume mounts and debug ports.

**Rationale**: Principle VII: this feature is the dedicated Infrastructure Scaffold; Windows Docker Desktop primary; single command brings stack up; backend must not require DB to start.

**Alternatives considered**: Host-only run (no Docker)—rejected; spec and constitution require Docker in this feature.

---

## 7. CI (GitHub Actions)

**Decision**: Workflow on push/PR to main; jobs: backend (uv install, Ruff lint/format, mypy, pytest with at least one passing test e.g. health, pip-audit), frontend (npm ci, ESLint, tsc --noEmit, npm audit), Docker build for both images. Branch protection: CI pass + 1 approval.

**Rationale**: FR-019–FR-021, SC-005; spec clarification for backend placeholder test.

**Alternatives considered**: Skipping backend tests in Phase 1—rejected per clarification (test harness must run in CI).

---

## 8. Scripts and documentation

**Decision**: Scripts in `scripts/` for generate-client, test, lint, build-docs; POSIX + PowerShell where needed; MkDocs + mkdocstrings; docs/adr/ with template and ADR-001 (stack choices); READMEs at root, backend, frontend.

**Rationale**: FR-004, FR-022–FR-024, SC-006–SC-007; Principle XI.

**Alternatives considered**: None; constitution and spec are explicit.

---

## 9. Backend test layout

**Decision**: `backend/tests/` mirrors `backend/app/`; at least one test in e.g. `tests/api/` or `tests/core/` that asserts GET /health returns 200.

**Rationale**: Principle IX (test directory mirrors app); spec clarification (placeholder test that passes in CI).

**Alternatives considered**: Flat tests/—rejected; constitution requires mirror structure.
