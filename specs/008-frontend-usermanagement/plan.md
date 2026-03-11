# Implementation Plan: CMMS User Management Frontend (Login, Shell, Dashboard, Entity Screens)

**Branch**: `008-frontend-usermanagement` | **Date**: 2026-03-10 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/008-frontend-usermanagement/spec.md`

**References**:  
- **Design**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`, nodeId `0:1` or per-screen).  
- **FRD**: `ref_docs/CMMS_User_Management_FRD.md`, `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§5.0–5.6).  
- **LDM**: `ref_docs/Logical_Data_Model.md`, `ref_docs/Logical+Data+Model 1.pdf`.  
- **007 API contracts**: `specs/007-user-management-api/contracts/`; updatedAt rules: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`.  
- **Alignment**: Project root `FRONTEND_FIGMA_ALIGNMENT.md`; design system `.specify/memory/design-system.md`.

---

## Summary

Build the CMMS User Management frontend from the Figma Make design: **login** (email + password → POST /api/v1/auth/login, redirect to **/platform**); **platform hub** with four module cards (User Management for System Admin and Tenant Admin only, with "Manage" and real metrics; Asset Monitoring, Reports and Analytics, Alerts and Notifications with "Coming Soon" per Figma Make); **User Management module** (shell with navy sidebar, header, breadcrumbs, tenant selector for System Admin, user menu, Back to Platform) and screens for **Dashboard**, **Tenants**, **Users**, **User Groups**, **Roles**, **Permissions**, **Audit Logs**, all wired to the 007 APIs via the generated client. No mock data; no demo mode; permission-based nav and visibility; optimistic locking (updatedAt or null) on update/status; structured error display (errorCode, message). Branding from `ref_docs/svg/` (e.g. perceptiv.svg). Stack: Vite, React 18+, TypeScript (strict), TanStack Router, TanStack Query, shadcn/ui, Tailwind; design alignment via Figma MCP (get_design_context, get_screenshot) and project design system.

---

## Technical Context

**Language/Version**: TypeScript (strict), Node 20 LTS (frontend runtime)  
**Primary Dependencies**: React 18+, Vite, TanStack Router, TanStack Query, Tailwind CSS, shadcn/ui, `@hey-api/openapi-ts` (generated client)  
**Storage**: N/A (frontend); session state in memory (access token); all persistent data from backend via 007 APIs  
**Testing**: Playwright E2E (auth, RBAC, CRUD) against running backend; unit/component tests as needed  
**Target Platform**: Web (modern browsers); local dev via Vite dev server; Dockerized frontend when stack is up  
**Project Type**: Web application (frontend only in this feature; backend exists per 006, 007)  
**Performance Goals**: Login to platform hub in under 30s; list screens paginated and responsive  
**Constraints**: No hand-written API wrappers; no mock entity or auth data in delivered app; routes per Principle XIV  
**Scale/Scope**: One SPA with /login, /platform, /usermanagement/*; ~15 routes; 4 platform cards; 7 User Management nav items + dashboard

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| **I. Layered / API-First** | Pass | Frontend consumes backend only via generated client (`frontend/src/client/`); no duplicate wrappers. |
| **II. Backend / Frontend separation** | Pass | Feature is frontend-only; business logic and auth remain in backend. |
| **III. Async-first backend** | N/A | Frontend feature. |
| **IV. Type safety** | Pass | TypeScript strict; client types from OpenAPI. |
| **V. Folder structure** | Pass | All new code under `frontend/src/` (pages, components, contexts, hooks, routes); client in `frontend/src/client/`. |
| **VI. No monoliths** | Pass | Clear boundaries: auth context, route guards, API via client. |
| **VII. Docker** | Pass | No change to Docker in this feature; frontend runs via npm run dev or existing compose. |
| **VIII. Security** | Pass | Token in memory; Bearer on client; generic 401 on login; no secrets in UI. |
| **IX. Testing** | Pass | E2E (Playwright) for auth, RBAC, CRUD per constitution; run against backend. |
| **X. Backend data layer** | N/A | Frontend feature. |
| **XI. Code quality** | Pass | ESLint, Prettier, TypeScript strict; design system and Figma for UI. |
| **XII. SOC 2** | Pass | Auth events and mutations logged by backend; frontend does not log secrets. |
| **XIII. SpecKit alignment** | Pass | Spec is technology-agnostic; plan documents stack and routes. |
| **XIV. Frontend routes** | Pass | /login, /platform (hub), /usermanagement/* (module prefix); Back to Platform → /platform. |
| **XV. Design & Figma** | Pass | Figma Make as reference; get_design_context, get_screenshot during implement; design system in `.specify/memory/design-system.md`. |

**Result**: All applicable principles pass. No violations to record in Complexity Tracking.

---

## Project Structure

### Documentation (this feature)

```text
specs/008-frontend-usermanagement/
├── plan.md              # This file
├── research.md           # Phase 0 (stack, Figma, auth, 007, permissions)
├── data-model.md        # Client state and API-consumed data; route/screen map ref
├── quickstart.md        # How to run and key references
├── contracts/
│   ├── frontend-routes.md   # Route tree, who can see what, API per screen
│   └── api-dependencies.md  # Auth + 007 endpoints consumed
└── tasks.md             # Created by /speckit.tasks (not by this command)
```

### Source Code (repository root)

This feature adds or modifies only under **frontend/**.

```text
frontend/
├── src/
│   ├── client/              # Generated API client (regenerate after backend OpenAPI changes)
│   ├── components/          # Reusable UI: layout (shell, platform hub), shared (tables, forms, error banner)
│   ├── contexts/            # Auth context (login, user, permissions, logout)
│   ├── hooks/               # Optional: useAuth, usePermissions, useTenantScope
│   ├── lib/                 # Utils, API client config (Bearer injection)
│   ├── pages/               # Route-level pages: login, platform hub, usermanagement/* (dashboard, tenants, users, groups, roles, permissions, audit-logs)
│   ├── routes/              # TanStack Router: root, /login, /platform, /usermanagement/* (with guards)
│   ├── services/            # Optional thin wrappers only if not duplicating client
│   └── utils/               # Helpers (e.g. role label from user, permission checks)
├── public/                 # Static assets if needed
└── tests/                  # Playwright E2E (auth, platform hub, User Management CRUD)
```

**Structure decision**: Existing `frontend/` layout is kept (Principle V). New work: routes under `src/routes/`, pages under `src/pages/` (or route co-located), layout and shared components under `src/components/`, auth in `src/contexts/`. Generated client remains in `src/client/`.

---

## Complexity Tracking

No constitution violations. Table left empty.

---

## Implementation Phases (recommended order)

Implement in the following order so that each step has its dependencies in place.

### Phase 1: Auth and routing foundation

1. **Auth context and client config**  
   - Auth context: login (POST /api/v1/auth/login), store access_token in memory, set Bearer on generated client; fetch current user (GET /api/v1/users/me) after login and on app load when token exists; derive role label; logout (POST /api/v1/auth/logout, clear token, redirect to /login).  
   - Ensure generated client is used for all API calls and that request interceptor or client config attaches Authorization: Bearer.

2. **Route tree (TanStack Router)**  
   - Public: `/login`.  
   - Protected: `/platform` (platform hub), `/usermanagement` (redirect to `/usermanagement/dashboard`), `/usermanagement/dashboard`, `/usermanagement/tenants`, `/usermanagement/users`, `/usermanagement/groups`, `/usermanagement/roles`, `/usermanagement/permissions`, `/usermanagement/audit-logs` (and detail routes with IDs where applicable).  
   - Guard: unauthenticated → redirect to `/login`.  
   - Guard: Standard User on any `/usermanagement/*` → redirect to `/platform` or 403.

3. **Login page**  
   - Single page at `/login`: email, password, Sign In; no demo credentials box; no role selector; branding from `ref_docs/svg/` (e.g. perceptiv.svg). On success → redirect to `/platform`. On 401 → generic message (no account-status disclosure). Layout per Figma + design system.

### Phase 2: Platform hub

4. **Platform hub page**  
   - Route `/platform`. Four module cards per Figma Make: User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications.  
   - User Management card: visible only to System Admin and Tenant Admin; "Manage" → navigate to `/usermanagement/dashboard`; show real metrics (e.g. from GET /users/me or aggregate APIs).  
   - Other three cards: show to all users with "Coming Soon" treatment per Figma Make (grey button + "Coming Soon" pill/badge).  
   - Greeting: e.g. "Welcome back, {name}" using current user from context.

### Phase 3: User Management shell and dashboard

5. **User Management layout (shell)**  
   - Wrapper for all `/usermanagement/*` routes: navy sidebar (#0d1f3c or design-system primary), header (64px), breadcrumbs, scrollable content.  
   - Sidebar: Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs — visibility by permission (from GET /users/me). No "Demo Mode".  
   - Header: tenant selector (System Admin only; data from GET /api/v1/tenants); user menu (name, email, role label, Sign Out).  
   - "Back to Platform" link → `/platform`. Logo from `ref_docs/svg/`.

6. **User Management dashboard**  
   - Screen at `/usermanagement/dashboard`: current user name and list of effective permission keys (from GET /users/me). Layout per Figma Make and design system.

### Phase 4: Entity list and detail screens

7. **Tenants**  
   - List: GET /api/v1/tenants (pagination, search, isActive); create/edit/detail/status using 007 contracts; updatedAt (or null) on update/status. Drawers or forms per Figma.

8. **Users**  
   - List: GET /api/v1/users (pagination, search, isActive, optional tenantId for System Admin); create/edit/detail/status; updatedAt and groupIds per contract; email immutable.

9. **User Groups**  
   - List: GET /api/v1/user-groups; create/edit/detail/status; updatedAt per contract.

10. **Roles**  
    - List: GET /api/v1/roles; create/edit/detail/status; updatedAt and permissionIds (deduplicated) per contract.

11. **Permissions**  
    - Read-only matrix: GET /api/v1/permissions; route and nav visible only to System Admin; 403 for others.

12. **Audit Logs**  
    - List: GET /api/v1/audit-logs (pagination, filters); Tenant Admin tenant-scoped; System Admin all or filter by tenantId; display ActionType as returned by API.

### Phase 5: Polish and E2E

13. **Error handling**  
    - All 400, 403, 409 responses: display structured errorCode and message (e.g. ErrorBanner or toast). Generic 401 on login.

14. **Remove mocks**  
    - Remove any mockData.ts, MOCK_USER_DB, or mock entity lists; ensure all data from generated client and 007/006 APIs.

15. **E2E tests**  
    - Playwright: login → platform hub → User Management (admins); login → platform hub (Standard User sees no User Management card); CRUD flows for at least one entity; permission-based nav visibility. Run against Dockerized or running backend.

---

## Artifacts produced by this command

| Artifact | Path |
|----------|------|
| Research | `specs/008-frontend-usermanagement/research.md` |
| Data model | `specs/008-frontend-usermanagement/data-model.md` |
| Contracts | `specs/008-frontend-usermanagement/contracts/frontend-routes.md`, `api-dependencies.md` |
| Quickstart | `specs/008-frontend-usermanagement/quickstart.md` |
| Plan | `specs/008-frontend-usermanagement/plan.md` (this file) |

**Next**: Run `/speckit.tasks` to break the plan into concrete tasks, or proceed to implementation using this plan and the spec.
