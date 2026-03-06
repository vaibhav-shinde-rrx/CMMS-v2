# Phase 6 — CI, Documentation & Backend Testing

**Feature:** (1) Complete CI and documentation if not fully covered in Phase 1: GitHub Actions (backend lint/typecheck/test/coverage/audit, frontend lint/tsc/audit, Docker build), MkDocs with mkdocstrings, ADR-001 or updates, scripts. (2) Backend test suite: pytest for User Management APIs — unit tests (services, schemas), integration tests (routes with test DB or rollback), permission (403), tenant isolation, 409/400/401; coverage ≥ 80% per constitution. (3) Optional: FRD/LDM alignment (e.g. user lockout, audit TenantId) if gaps remain.

**Dependencies:** Phase 4 done (APIs implemented). Phase 1 may already include basic CI; this phase fills gaps and adds the backend test suite.

**Output artifacts:** `.specify/specs/006-ci-docs-testing/spec.md`, `plan.md`, `tasks.md`. Test modules in `backend/tests/`; CI workflow and script updates as needed.

**Reference:** Constitution (Principles IX testing, XI documentation, XII SOC 2). **FRD:** status codes, error codes, validation and business rules for test assertions.

---

## Input reference

| Step    | FRD | Data model | Constitution | Design system | Figma | Other |
|---------|-----|------------|--------------|---------------|-------|-------|
| Specify | **Yes** (test behaviour, status/error codes) | No | **Yes** | No | No | API contracts (Phase 4 specs/OpenAPI) |
| Clarify | Yes (if asked) | Optional (fixtures) | Yes | No | No | **Spec** |
| Plan    | Optional | Optional | **Yes** | No | No | **Spec** |
| Tasks   | No | No | Optional | No | No | **Spec**, **Plan** |
| Implement | No | No | No | No | No | **Tasks**, **Spec** |

---

## Step 1: Specify

**Command:** `/speckit.specify`  
**When:** After Phase 4. Use if Phase 1 CI was minimal or you want a dedicated spec for CI/docs + testing.

**Prompt to paste:**

> /speckit.specify
>
> I am completing CI/documentation and adding the backend test suite for the CMMS User Management layer. The constitution is at `.specify/memory/constitution.md` (Principles IX testing, XI documentation, XII SOC 2). The FRD is at `ref_docs/CMMS – User Management Module – FRD 1.pdf` (status codes, error codes, validation and business rules). Phase 4 (Tenant, User, Group, Role, Permission APIs) is implemented. Ensure tests validate API contracts and FRD behaviour; CI enforces coverage and quality.
>
> ### What I'm Building
>
> **1. CI (if not complete from Phase 1)**  
> GitHub Actions: backend (uv, Ruff check + format, mypy, pytest with coverage — fail if below 80%, pip-audit); frontend (install, ESLint, tsc --noEmit, npm audit); Docker build. Coverage artifact. Branch protection: CI pass + 1 approval. Scripts: test.sh, lint.sh, build-docs.sh, generate-client (run in CI and on Windows).
>
> **2. Documentation**  
> MkDocs with mkdocstrings for Python API docs. docs/adr/ with ADR-001 (or update) for stack rationale. Backend and frontend READMEs with setup and test instructions.
>
> **3. Backend test suite**  
> Pytest: (a) Unit tests for services and Pydantic schemas where useful. (b) Integration tests for all User Management API endpoints (Phase 4) using test DB or transactional rollback. Cover: success paths; permission denial (403); tenant isolation (user in tenant A cannot access tenant B); duplicate and validation errors (409, 400); auth (401 for missing/invalid JWT). Fixtures: authenticated user with permissions, tenant context, sample entities (tenant, user, group, role, permission). No production data. Achieve backend coverage ≥ 80%.
>
> **4. Optional: FRD/LDM alignment**  
> If FRD or LDM specify user lockout (e.g. 5 failures → 15 min), audit TenantId, or similar and not yet implemented, add migrations and behaviour in this phase or call out as a follow-up spec. Otherwise out of scope.
>
> ### User Stories
>
> - **As a developer**, I run pytest and see all User Management API contracts exercised; failures indicate regression.
> - **As a reviewer**, CI runs this suite and fails if coverage drops below 80% or lint/type/audit fails.
> - **As an auditor**, CI and tests support SOC 2 and traceability.
>
> ### Success Criteria
>
> - [ ] CI runs on push/PR; backend and frontend jobs pass; Docker build succeeds.
> - [ ] pytest runs in CI; all tests pass; backend coverage ≥ 80%.
> - [ ] At least one test per endpoint (success path); permission tests (403); tenant isolation tests; 409/400/401 covered where applicable.
> - [ ] MkDocs builds; ADR and READMEs updated.
> - [ ] Scripts run in CI and on Windows.
>
> ### Out of Scope
>
> - Frontend or E2E tests (separate scope).
> - Load or performance testing.
> - Production deployment.

---

## Steps 2–7 (summary)

- **Clarify:** FRD + Constitution + Spec for test cases or CI behaviour.
- **Plan:** Spec + Constitution; order: test infra and fixtures → test modules per API (tenants, users, groups, roles, permissions) → auth/error tests; then CI/docs gaps if any.
- **Tasks:** Spec + Plan.
- **Implement:** Tasks + Spec; run pytest with coverage; confirm CI includes suite.

---

## Verification

- [ ] CI passes; backend coverage ≥ 80%.
- [ ] At least one test per endpoint; 403, tenant isolation, 409/400/401 covered.
- [ ] MkDocs builds; ADR and READMEs current.
- [ ] Scripts run in CI and on Windows.
