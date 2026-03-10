<!--
Sync Impact Report
==================
Date: 2026-03-10
Version change: 1.2.0 → 1.3.0
Bump: MINOR — Principle XIV (Frontend Route & Module Convention) and Principle XV (Design & Figma Usage) added.
Modified principles/sections:
  - New Principle XIV: Frontend routes MUST use module prefix; platform hub at / or /platform; module routes under e.g. /usermanagement, /assets.
  - New Principle XV: When to use Figma/Figma MCP (new module/screen, major layout) vs when to use design system only (small tweaks); which MCP tools to prefer; optional tools; alignment doc reference in Specify/Implement.
  - Constitution Check gate: principles I–XV (was I–XIII).
Added sections: XIV, XV.
Removed sections: (none).
Templates: Not modified; plan template Constitution Check refers to "constitution file" — agents must verify I–XV.
Follow-up: Phase 5 frontend plan and FRONTEND_FIGMA_ALIGNMENT.md updated to reference routes and Figma usage per XIV–XV.
-->

<!--
Sync Impact Report
==================
Date: 2026-03-06
Version change: (none) — initial creation from ref_docs
Bump: N/A — Constitution and design system copied from ref_docs/constitution.md and ref_docs/design-system.md as-is per user request.
Modified principles/sections: (none)
Added sections: (none)
Removed sections: (none)
Templates:
  - .specify/templates/plan-template.md — ✅ no change (Constitution Check remains "from constitution file").
  - .specify/templates/spec-template.md — ✅ no change.
  - .specify/templates/tasks-template.md — ✅ no change (Path Conventions already align with Principles V and IX).
Follow-up: None. Design system placed at .specify/memory/design-system.md for constitution reference.
-->

<!--
Sync Impact Report
==================
Date: 2026-03-02
Version change: 1.1.0 → 1.2.0
Bump: MINOR — Principle IX (Testing Discipline) materially expanded: backend test layout, async patterns, isolated DB fixtures; frontend E2E scope and execution target.
Modified principles/sections:
  - Principle IX: Backend — test directory MUST mirror backend/app/ under backend/tests/; 80% coverage enforced in CI; async test patterns (pytest-asyncio, async def test_*) required for async code; isolated test DB fixtures (no shared mutable state). Frontend — Playwright E2E MUST cover all critical flows (auth, RBAC, CRUD) and MUST be executed against the Dockerized backend stack.
Added sections: (none)
Removed sections: (none)
Templates:
  - .specify/templates/plan-template.md — ✅ no change (Constitution Check remains "from constitution file").
  - .specify/templates/spec-template.md — ✅ no change.
  - .specify/templates/tasks-template.md — ✅ updated (Path Conventions: added backend/tests/ mirror of backend/app/ per Principle IX).
Follow-up: CI workflow should enforce backend/tests/ mirror of app/ and 80% coverage; Playwright config should target Dockerized backend (e.g. baseURL from env when backend is up).
-->

<!--
Sync Impact Report (previous)
==================
Date: 2026-02-27
Version change: 1.0.0 → 1.1.0
Bump: MINOR — five explicit technical decisions added (async engine, frontend runtime, Docker timing, JWT library, repository location).
Modified principles/sections:
  - Principle I: Repository/DB layer table — added repositories/ subfolder; location now backend/app/db/ with repositories in backend/app/db/repositories/.
  - Principle III: Added explicit AsyncEngine + asyncpg + AsyncSession requirement; session centralized in backend/app/db/session.py.
  - Principle V: Backend tree — db/ now includes repositories/; Project root — Docker/compose noted as introduced in dedicated Infrastructure Scaffold feature.
  - Principle VII: Added "Docker timing" — Docker structure introduced in dedicated Infrastructure Scaffold feature, not in initial repo-only scaffold.
  - Principle VIII: Auth — JWT library standardized to PyJWT.
  - Principle X: Session management — explicit SQLAlchemy 2.x AsyncEngine + asyncpg + AsyncSession in session.py.
  - Stack & Deployment Reference: Auth → PyJWT; Frontend runtime → Node 20 LTS + npm (single lockfile); Infrastructure note for Docker timing.
Added sections: (none)
Removed sections: (none)
Templates:
  - .specify/templates/plan-template.md — ✅ no change (Constitution Check remains "from constitution file").
  - .specify/templates/spec-template.md — ✅ no change.
  - .specify/templates/tasks-template.md — ✅ updated (Path Conventions: added backend/app/, backend/app/db/repositories/, frontend/src/ per Principle V).
Follow-up: Ensure 001-project-scaffold plan/contracts reference db/repositories/ when backend DB layer is implemented; Infrastructure Scaffold feature spec to add docker/, compose.
-->

# Project Constitution

## Preamble

This constitution defines the non-negotiable architectural principles, quality standards, security controls, and governance rules for this project. It is the authoritative source of truth for all Spec-Driven Development (SDD) artifacts — specifications, plans, tasks, and implementations. Every AI agent, every pull request, and every design review MUST comply with this document. Deviations require explicit justification recorded in the plan's Complexity Tracking table and, for structural changes, a formal amendment to this constitution.

---

## Core Principles

### I. Layered Separation & API-First Contract

The backend MUST follow strict separation of concerns with distinct layers:

| Layer | Responsibility | Location |
|---|---|---|
| **Router / API** | HTTP routing, request parsing, response serialization | `backend/app/api/` |
| **Schema / DTO** | Request and response contracts (Pydantic / SQLModel) | `backend/app/schemas/` |
| **Service** | Domain logic, orchestration, business rules | `backend/app/services/` |
| **Repository / DB** | Persistence, queries, transactions; repository classes | `backend/app/db/` (repositories in `backend/app/db/repositories/`) |
| **Models** | ORM table definitions | `backend/app/models/` |
| **Config** | Settings, environment, constants | `backend/app/core/` |

The API layer MUST NOT contain business logic; it MUST delegate to the service layer. Services contain domain logic and orchestrate repositories. The DB / repository layer handles persistence only. Cross-layer dependencies MUST flow in one direction: **API → Service → Repository / DB**. No reverse or circular calls.

The OpenAPI schema produced by the backend (`/api/v1/openapi.json`) is the authoritative API contract. The frontend MUST consume the backend exclusively through a generated client (`frontend/src/client/` via `@hey-api/openapi-ts`). After any backend change that affects the OpenAPI schema, the frontend client MUST be regenerated (`scripts/generate-client.sh`) and the result committed in the same changeset or an immediate follow-up.

No hand-written API wrappers that duplicate or override the generated client for the same endpoints. New code MUST respect SOLID principles and explicit DAO / DTO layering.

**Rationale**: Predictable layer boundaries enable maintainability, testability, and extensibility. The generated client keeps frontend and backend in sync and preserves type safety across the boundary.

---

### II. Backend / Frontend Separation

The workspace has two first-class surfaces:

| Surface | Stack | Root |
|---|---|---|
| **Backend** | FastAPI, SQLModel, Pydantic, PostgreSQL | `backend/` |
| **Frontend** | React, TypeScript, Vite, Tailwind CSS, shadcn/ui | `frontend/` |

Each surface MUST be independently buildable, testable, and deployable with clear ownership boundaries. The backend MUST NOT depend on frontend code or tooling. The frontend MUST NOT implement business logic that belongs in the API (e.g. validation rules that affect persistence, authorization decisions). Shared behavior is expressed solely via the API contract and documentation (README, deployment docs).

**Rationale**: Enables parallel development, clear ownership, and avoids hidden cross-surface coupling.

---

### III. Async-First Backend

The backend MUST be designed async-first. All new I/O-bound operations — database queries, HTTP calls, message queues, file access — MUST use async APIs (`async def`, `await`). Use async-compatible libraries (e.g. `httpx.AsyncClient` for HTTP).

- **Database**: Database access MUST use SQLAlchemy 2.x `AsyncEngine` with the `asyncpg` driver and the `AsyncSession` pattern. Engine and session creation MUST be centralized in `backend/app/db/session.py`; MUST NOT create additional engine or session modules elsewhere. All repository and service code that touches the database MUST use the async session from this module.

Synchronous fallback is permitted ONLY when a dependency has no async API; such cases MUST be wrapped with `run_in_executor` or documented as a known limitation.

**Rationale**: FastAPI is built for concurrency; async-first design preserves scalability and aligns with production-grade Python services. A single session module avoids multiple engine lifecycles and ensures consistent async usage.

---

### IV. Type Safety End-to-End

The backend MUST use Pydantic v2 / SQLModel for all request/response validation, settings, and internal DTOs. All functions MUST have complete type annotations (parameters and return types). The frontend MUST use TypeScript in strict mode and the generated API client for all backend communication so that types flow from the OpenAPI schema into the UI. Backend configuration (environment variables) MUST be validated at startup via Pydantic `BaseSettings`; frontend configuration MUST be typed where consumed.

**Rationale**: Reduces runtime errors, documents contracts in code, and enables static analysis across the full stack.

---

### V. Folder Structure

All new features MUST integrate within the established folder structure. MUST NOT create structural folders or modules outside these paths without a formal amendment.

**Backend** (`backend/`):

```
backend/
├── app/
│   ├── api/              # Route handlers (versioned: v1/, v2/)
│   ├── core/             # Config, settings, security, shared deps
│   ├── db/               # Engine, session, init_db; repository classes in db/repositories/
│   │   └── repositories/ # Repository classes (one per aggregate or domain)
│   ├── models/           # SQLModel table models (one file per domain entity)
│   ├── schemas/          # Pydantic / SQLModel DTOs (request/response)
│   ├── services/         # Domain logic and orchestration
│   ├── tasks/            # Background / async tasks (Celery, ARQ, etc.)
│   └── utils/            # Pure utility functions
├── alembic/              # Alembic migrations config and versions
├── tests/                # Pytest test suite
└── pyproject.toml        # Project metadata, dependencies (uv managed)
```

**Frontend** (`frontend/`):

```
frontend/
├── src/
│   ├── client/           # Auto-generated API client (DO NOT edit manually)
│   ├── components/       # Reusable UI components
│   ├── contexts/         # React contexts
│   ├── hooks/            # Custom React hooks
│   ├── lib/              # Shared utilities, helpers, constants
│   ├── pages/            # Route-level page components
│   ├── services/         # Frontend service wrappers (if needed beyond client/)
│   └── utils/            # Pure utility functions
├── tests/                # Playwright E2E tests
└── package.json
```

**Project root**:

```
/
├── backend/
├── frontend/
├── scripts/              # Cross-cutting scripts (generate-client, test, lint)
├── docs/                 # Generated documentation output
├── docker/               # Dockerfiles (added in dedicated Infrastructure Scaffold feature)
├── compose.yml           # Core Docker Compose (added in dedicated Infrastructure Scaffold feature)
├── compose.override.yml  # Local-only overrides (added in dedicated Infrastructure Scaffold feature)
├── .specify/             # SDD artifacts (memory/, specs/, templates/)
└── .github/              # CI workflows, PR templates
```

Frontend visual design MUST comply with the design system defined in `.specify/memory/design-system.md`. All components, colors, typography, spacing, and iconography choices MUST align with that document.

**Rationale**: A consistent, predictable structure reduces onboarding cost, merge conflicts, and tooling surprises. Declaring it upfront in a greenfield project prevents organic drift.

---

### VI. No Monoliths or Tight Coupling

Components MUST communicate via well-defined interfaces: API contracts, service interfaces, and message / event mechanisms where appropriate. Cross-layer dependencies MUST flow in one direction (see Principle I). Services MUST NOT call each other in circular patterns; shared logic MUST be extracted to utility or domain modules. Introducing new shared infrastructure (event bus, caching layer, pub/sub) MUST be justified and documented in both the plan and this constitution.

**Rationale**: Loose coupling and clear interfaces allow independent evolution, easier testing, and safer deployments.

---

### VII. Docker & Build Reproducibility

- **Docker timing**: Docker structure (`docker/`, `compose.yml`, `compose.override.yml`) is introduced in a **dedicated Infrastructure Scaffold feature**, not in the initial repository-only scaffold. Until that feature is implemented, local development MAY use host-installed runtimes (e.g. `uv`, npm) only. After the Infrastructure Scaffold is in place, the following rules apply.
- **Local development**: Docker Desktop on Windows is the primary local environment. All services (backend, frontend, PostgreSQL, supporting tools) are defined in `compose.yml`. Local-only overrides (port mappings, volume mounts, dev tools like Adminer or Mailpit) go in `compose.override.yml`. `docker compose up --build` MUST bring up a fully functional stack from a clean state.
- **Reproducibility**: All Dockerfiles MUST build successfully on a clean machine and in CI with no interactive prompts and no reliance on host-specific state. Install steps MUST honor SSL verification; MUST NOT use `curl -k`, `NODE_TLS_REJECT_UNAUTHORIZED=0`, or any equivalent SSL bypass.
- **Layer caching**: Dockerfile layer order MUST prioritize cache efficiency — base image and system packages first, dependency installs next (`uv sync` / `npm ci`), application code last. Avoid copying entire repo trees earlier than needed.
- **Dependencies**: Do not upgrade dependencies (backend, frontend, or Docker base images) unless required for a feature, security fix, or documented bug. When upgrading, pin versions explicitly and document the reason in the commit message.
- **Compose stability**: Preserve Docker Compose service names unless a change is required. New services or ports MUST be documented in `compose.yml` comments and in `docs/`.
- **Cross-platform**: Scripts in `scripts/` MUST work in both Linux (CI, containers) and Windows (PowerShell / Git Bash on the developer workstation). Use POSIX-compatible shell where possible; provide `.ps1` equivalents where necessary.

**Rationale**: Reliable containerized builds are the foundation for consistent development, testing, and deployment across Windows desktops and Linux CI runners. Introducing Docker in a dedicated feature keeps the initial scaffold minimal and avoids mixing repo structure with infrastructure.

---

### VIII. Security & Configuration

- **Secrets management**: Secrets (`SECRET_KEY`, `DATABASE_URL`, `POSTGRES_PASSWORD`, API keys) MUST be supplied via environment variables or a secret store. Secrets MUST NOT be committed to the repository, including in `.env.example` (use placeholder values like `changethis` in examples only). Production deployments MUST use strong, unique, rotated values.
- **Authentication & authorization**: JWT-based authentication using **PyJWT** for token encode/decode (simpler, stable, widely adopted). Password hashing MUST use a secure algorithm (bcrypt via `passlib` or equivalent). Authorization checks MUST be enforced at the API layer via dependency injection, not buried in service logic.
- **Input validation**: All user input MUST be validated via Pydantic schemas before reaching the service layer. No raw request data in services or repositories.
- **Transport security**: All production traffic MUST be over HTTPS. No SSL bypass in any layer.
- **Dependency security**: Run `pip audit` (or equivalent) in CI. Address CRITICAL and HIGH vulnerabilities before merging.

**Rationale**: Defense-in-depth security posture, aligned with SOC 2 expectations and modern web application standards.

---

### IX. Testing Discipline

- **Backend**: Tests live under `backend/tests/`. The test directory structure MUST mirror `backend/app/` (e.g. `backend/tests/api/`, `backend/tests/core/`, `backend/tests/services/`, `backend/tests/db/repositories/`) so that test modules align with application layers. Pytest is the standard runner. Minimum code coverage target: **80%**, enforced in CI. New features that change behaviour MUST add or update tests. Backend tests that exercise async code (database, HTTP, async services) MUST use async test patterns (`pytest-asyncio`, `async def test_*`). Tests MUST use isolated test database fixtures (e.g. separate test DB, transaction rollback per test, or ephemeral DB per run) so that no test relies on shared mutable state or production data.
- **Frontend**: E2E tests use Playwright under `frontend/tests/`. The frontend MUST include Playwright E2E tests for all critical flows: authentication, RBAC (role-based access control), and CRUD operations. These E2E tests MUST be executed against the Dockerized backend stack (e.g. `docker compose up -d --wait backend` then `npx playwright test`); they MUST NOT rely on mock-only backends for critical flow validation.
- **CI gates**: All of the following MUST pass before merge — backend tests (with coverage report meeting the 80% minimum), frontend E2E tests, linting (Ruff + ESLint), type checking (`mypy` + TypeScript strict), and dependency audit. Coverage reports MUST be generated and stored as CI artifacts.
- **Test data**: Tests MUST NOT rely on production data. Use factories, fixtures, or seeded test databases. Test data creation MUST be idempotent.

**Rationale**: Comprehensive, automated testing prevents regressions, provides confidence for refactoring, and satisfies SOC 2 change management controls. Mirroring app structure in tests improves discoverability and keeps test scope aligned with layers. Async patterns and isolated DB fixtures ensure backend tests are reliable and do not flake. E2E tests against the real Dockerized stack validate auth, RBAC, and CRUD end-to-end.

---

### X. Backend Data Layer (Models, Migrations, Seeding)

The backend data layer MUST follow these rules. Do not deviate from the core stack: FastAPI, SQLModel, Alembic, PostgreSQL.

- **Models**: Organized as a package under `backend/app/models/` — one file per domain entity (e.g. `models/user.py`, `models/item.py`). `models/__init__.py` MUST re-export all table models so Alembic and other consumers see them. Table models: `class X(SQLModel, table=True)`. Schema / DTO models: `class X(SQLModel)` without `table=True`. Use `SQLModel` and `Field` only; MUST NOT use `Column()`, `mapped_column()`, or `DeclarativeBase`.
- **Migrations**: One migration per logical change, created via Alembic autogenerate inside the backend container: `docker compose exec backend alembic revision --autogenerate -m "description"`. `downgrade()` MUST never be empty — it MUST reverse the migration. Hand-written SQL is permitted ONLY when autogenerate cannot produce the required change; such exceptions MUST be documented in the migration file and in the plan.
- **Seeding**: Seeding MUST happen only in `init_db()` in `backend/app/db/init_db.py`. MUST NOT seed via Alembic migrations. Seeding MUST be idempotent (check-before-insert).
- **Session management**: Use SQLAlchemy 2.x `AsyncEngine` with the `asyncpg` driver and `AsyncSession` pattern, centralized in `backend/app/db/session.py`. MUST NOT create additional engine or session modules. All database access MUST go through the session provided by this module.

**Rationale**: Modular model organization scales with the schema; strict ORM and migration conventions reduce drift, conflicts, and deployment risk.

---

### XI. Code Quality & Documentation

- **Python**: Python 3.12+. Ruff for linting and formatting (replaces flake8 + black + isort). All functions and classes MUST have type annotations. Docstrings MUST follow Google style and describe purpose, parameters, returns, and exceptions. MUST NOT use `# type: ignore` without an inline justification comment.
- **TypeScript**: ESLint + Prettier. Strict mode enabled. Components MUST have JSDoc or TSDoc comments for props and public interfaces.
- **Auto-generated documentation**: Backend API documentation is auto-generated from code docstrings and type annotations via MkDocs with `mkdocstrings` (Python handler). The output lives in `docs/` and is built via `scripts/build-docs.sh`. Docstring coverage MUST be checked in CI (e.g. `interrogate` with a minimum threshold of 80%). OpenAPI / Swagger UI (`/docs`, `/redoc`) serves as the interactive API reference.
- **Architectural Decision Records (ADRs)**: Significant architectural decisions (new dependencies, pattern changes, infrastructure additions) MUST be documented as ADRs in `docs/adr/` using the lightweight MADR format.

**Rationale**: Consistent code style, comprehensive type annotations, and auto-generated docs reduce onboarding friction, improve maintainability, and satisfy SOC 2 documentation requirements.

---

### XII. SOC 2 Compliance

This project MUST maintain controls aligned with SOC 2 Type II (Trust Services Criteria). The following controls are non-negotiable:

- **Audit logging**: All authentication events (login, logout, failed attempts, password changes), authorization decisions (access granted/denied to protected resources), and data mutations (create, update, delete on sensitive entities) MUST be logged with timestamp, actor identity, action, resource, and outcome. Logs MUST be structured (JSON) and MUST NOT contain secrets, passwords, or full PII in plaintext.
- **Access control**: Role-Based Access Control (RBAC) MUST be implemented. The principle of least privilege applies — users and services receive only the permissions they need. Admin actions MUST require elevated privileges, enforced at the API layer.
- **Change management**: All code changes MUST go through pull requests with at least one approval. CI MUST pass before merge. Direct pushes to `main` / `production` branches MUST be disabled. Deployment is automated and traceable (tagged releases or SHA-pinned deploys).
- **Encryption**: Data at rest MUST be encrypted (PostgreSQL with disk-level or TDE encryption in production). Data in transit MUST be encrypted (TLS 1.2+). Secrets at rest MUST be stored in a secret manager, not in plaintext config files.
- **Incident response**: Error tracking (e.g. Sentry) and uptime monitoring MUST be configured for production. Health check endpoints (`/health`, `/ready`) MUST be implemented and monitored.
- **Data retention & backup**: Database backups MUST be automated and tested. Retention policies MUST be documented. PII handling MUST comply with applicable regulations.
- **Vulnerability management**: Dependency audits (`pip audit`, `npm audit`) MUST run in CI. CRITICAL and HIGH findings MUST be addressed before production deployment.

**Rationale**: SOC 2 compliance is a business requirement. Embedding these controls into the constitution ensures they are enforced from day one rather than retrofitted.

---

### XIII. Production Readiness & SpecKit Alignment

The project MUST be treated as an evolving production system from inception. Production-readiness standards — observability, security, error handling, and migration safety — apply to all features, not just "production releases."

SpecKit artifacts MUST align with this constitution:

- **Specs** (`/speckit.specify`): Feature specifications MUST be scoped to the layered model (Principle I). New API endpoints MUST describe clear service and persistence boundaries. Specs MUST remain technology-agnostic (what and why, not how).
- **Plans** (`/speckit.plan`): Every implementation plan MUST include a Constitution Check gate. The plan MUST document tech stack choices and justify them against this constitution. Plans contain the "how."
- **Tasks** (`/speckit.tasks`): Task lists MUST use path conventions matching the repository (`backend/app/`, `frontend/src/`). Task categorization MUST reflect the principle-driven structure (API, service, DB, frontend, infra).
- **Analysis** (`/speckit.analyze`): Cross-artifact consistency checks MUST include constitutional compliance. CRITICAL violations block implementation.
- **Client generation**: After any backend API change affecting the OpenAPI schema, the frontend client MUST be regenerated and committed as part of the same changeset.

**Rationale**: Consistency between governance artifacts and implementation keeps the system coherent as it evolves under SDD.

---

### XIV. Frontend Route & Module Convention

The application is or will be part of a larger CMMS platform (User Management, Asset Management, Work Orders, etc.). Frontend routes MUST use a **module prefix** so each module has a distinct URL namespace.

- **Platform hub:** A single entry path (e.g. `/` or `/platform`) MUST act as the platform landing where users see module entry points (e.g. cards or links to User Management, Asset Management). This is the target for "Back to Platform" or equivalent when inside a module.
- **Module routes:** Each module MUST live under a consistent prefix (e.g. `/usermanagement`, `/assets`). Examples: User Management dashboard at `/usermanagement` or `/usermanagement/dashboard`; entity routes at `/usermanagement/tenants`, `/usermanagement/users`, etc. New modules MUST follow the same pattern.
- **Benefits:** Avoids route collisions when adding modules, supports per-module code-splitting and lazy loading, keeps URLs bookmarkable and self-documenting, and makes navigation to the platform hub unambiguous.

**Rationale**: Enterprise multi-module SPAs commonly use module-prefixed routes (e.g. Salesforce, ServiceNow). Defining this upfront prevents flat routes that collide later and keeps the plan aligned with the eventual platform.

---

### XV. Design & Figma Usage

Not every UI change requires a Figma design or Figma MCP.

- **When to use Figma / Figma Make and Figma MCP:** (a) Implementing a new module or screen from an existing Figma or Figma Make design; (b) Major layout or structural changes that have a design reference. In these cases, use Figma MCP (e.g. `get_design_context`, `get_screenshot`) during **Specify** and **Implement** to align layout, spacing, and components. Prefer `get_design_context` for structure and tokens; use `get_screenshot` for visual reference; use `get_metadata` or `get_variable_defs` when the design is complex or token sync is needed.
- **When not to require Figma:** Small tweaks (copy, spacing, bug fixes, accessibility), or changes that are fully specified by the existing design system (`.specify/memory/design-system.md`). In those cases, follow the design system and project patterns without a new Figma round-trip.
- **Optional Figma MCP tools:** `create_design_system_rules`, `get_code_connect_map`, `add_code_connect_map`, `get_code_connect_suggestions` are optional and used when linking Figma components to codebase components or encoding design rules. They are not required for every implementation.
- **Alignment doc:** When a phase uses a Figma Make design, the project MAY maintain an alignment document (e.g. `FRONTEND_FIGMA_ALIGNMENT.md`) that records what was inferred from the design, gaps vs FRD/LDM, and decisions (auth, routes, branding). Reference it during **Specify** (so the spec reflects those decisions) and **Implement** (so the implementer applies them).

**Rationale**: Figma and MCP are powerful for design-to-code but are not mandatory for every change. Clarifying when to use them avoids over-reliance and keeps small iterations fast while still aligning large features with design.

---

## Stack & Deployment Reference

| Layer | Technology | Notes |
|---|---|---|
| **Backend runtime** | Python 3.12+ | Managed via `uv` (lock file: `uv.lock`) |
| **Backend framework** | FastAPI | Async-first, OpenAPI auto-generation |
| **ORM / validation** | SQLModel + Pydantic v2 | Table models and DTOs |
| **Migrations** | Alembic | Autogenerate; run in container |
| **Database** | PostgreSQL 16+ | Production and local (via Docker) |
| **Auth** | PyJWT + bcrypt | Stateless token-based; PyJWT for encode/decode |
| **Frontend runtime** | Node 20 LTS | npm only; single runtime, single lockfile (`package-lock.json`) |
| **Frontend framework** | React 18+ + TypeScript (strict) | Vite for build tooling |
| **UI library** | Tailwind CSS + shadcn/ui | Utility-first styling |
| **Design system** | `.specify/memory/design-system.md` | Regal Rexnord / Perceptiv theme |
| **Icons** | Lucide React (`lucide-react`) | Exclusive icon library |
| **Routing / data** | TanStack Router + TanStack Query | Type-safe routing and server state |
| **API client** | `@hey-api/openapi-ts` | Generated from backend OpenAPI schema |
| **Testing (backend)** | Pytest + pytest-asyncio + coverage | Min 80% coverage |
| **Testing (frontend)** | Playwright | E2E against running stack |
| **Linting (backend)** | Ruff | Lint + format in one tool |
| **Linting (frontend)** | ESLint + Prettier | Strict TypeScript rules |
| **Type checking** | mypy (backend) + tsc (frontend) | CI-enforced |
| **Documentation** | MkDocs + mkdocstrings | Auto-generated from docstrings |
| **Docstring coverage** | interrogate | Min 80% threshold |
| **Infrastructure** | Docker Compose (dev + prod) | Introduced in dedicated Infrastructure Scaffold feature; Docker Desktop on Windows for local once added |
| **Reverse proxy** | Nginx (prod) / Traefik (optional) | HTTPS termination |
| **CI/CD** | GitHub Actions | All gates enforced before merge |
| **Error tracking** | Sentry (or equivalent) | Production observability |
| **Audit logging** | Structured JSON logs | SOC 2 aligned |

---

## Development Workflow

### Local Development (Windows + Docker Desktop)

1. Clone the repository.
2. Copy `.env.example` to `.env` and fill in local values.
3. Run `docker compose up --build` — this brings up backend, frontend, PostgreSQL, and dev tools.
4. Backend is available at `http://localhost:8000`; frontend at `http://localhost:5173`; API docs at `http://localhost:8000/docs`.
5. For backend-only work outside Docker: `cd backend && uv sync && uv run fastapi dev`.
6. For frontend-only work outside Docker: `cd frontend && npm install && npm run dev`.

### Key Commands

| Task | Command |
|---|---|
| Start full stack | `docker compose up --build` |
| Run backend tests | `docker compose exec backend uv run pytest --cov` |
| Run frontend E2E | `docker compose up -d --wait backend && cd frontend && npx playwright test` |
| Create migration | `docker compose exec backend alembic revision --autogenerate -m "description"` |
| Apply migrations | `docker compose exec backend alembic upgrade head` |
| Regenerate API client | `./scripts/generate-client.sh` (or `.ps1` on Windows) |
| Build docs | `./scripts/build-docs.sh` |
| Lint (backend) | `cd backend && uv run ruff check . && uv run ruff format --check .` |
| Lint (frontend) | `cd frontend && npm run lint` |
| Type check (backend) | `cd backend && uv run mypy app/` |
| Dependency audit | `cd backend && uv run pip-audit && cd ../frontend && npm audit` |

### Constitution Check Gate

Every implementation plan (`/speckit.plan`) MUST include a Constitution Check before Phase 0 (research) and again after Phase 1 (design). The gate verifies:

- All principles (I–XV) are respected.
- Folder structure (Principle V) is preserved.
- SOC 2 controls (Principle XII) are addressed for any feature touching auth, data mutations, or infrastructure.
- New dependencies or structural changes are justified in the Complexity Tracking table.
- Phase constraints (below) are not violated.

---

## Phase 0 Constraints (Greenfield Bootstrap)

The following constraints apply to the initial project bootstrap phase. They MUST be reviewed and amended when the phase advances.

- Scope is limited to: project scaffold, core auth (registration, login, JWT), RBAC foundation, base CRUD patterns, CI pipeline, Docker setup (in a dedicated Infrastructure Scaffold feature), and documentation infrastructure.
- MUST NOT introduce domain-specific business logic until the foundation is validated and this phase is formally closed.
- MUST NOT add optional infrastructure (caching, message queues, event bus, search) until justified by a feature spec in a subsequent phase.
- MUST NOT add third-party SaaS integrations (payment, email, SMS) in this phase.
- MUST NOT create folders outside the structure defined in Principle V without a formal amendment.

> **When this phase advances**: Amend this section to remove or relax constraints that no longer apply, bump the version, and file a Sync Impact Report.

---

## Governance

- **Authority**: This constitution supersedes ad-hoc architectural decisions. When in conflict with any other document (README, deployment guide, inline comments), this constitution wins.
- **Amendments**: Document the change in this file. Add a Sync Impact Report at the top. Update the version (semantic: MAJOR.MINOR.PATCH). Set "Last Amended" to the amendment date. Propagate any template or SpecKit command updates so they stay consistent.
- **Versioning**: MAJOR = backward-incompatible principle removal or redefinition. MINOR = new principle or materially expanded section. PATCH = clarifications, typos, non-semantic refinements.
- **Compliance**: All PRs and design reviews MUST verify compliance. Exceptions MUST be justified in the plan's Complexity Tracking table. Structural exceptions additionally require an amendment to this constitution.
- **Review cadence**: This constitution SHOULD be reviewed at the end of each development phase or quarterly, whichever comes first.

---

**Version**: 1.3.0 | **Ratified**: 2026-02-25 | **Last Amended**: 2026-03-10
