# Implementation Plan: User Management Shell and Dashboard — Figma Make Alignment

**Branch**: `013-um-shell-dashboard-figma` | **Date**: 2026-03-11 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/013-um-shell-dashboard-figma/spec.md`

**References**:
- **Figma Make design**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`). **MainLayout** (shell) and **Dashboard** (UM dashboard content) = source of truth. Use `get_design_context` and `get_screenshot` for shell and dashboard during implementation; screenshots = visual source of truth.
- **API contracts**: `specs/007-user-management-api/contracts/` (tenants-api.md, users-api.md, user-groups-api.md, roles-api.md, permissions-api.md, audit-logs-api.md); **request-schema updates**: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`.
- **Existing frontend**: `specs/008-frontend-usermanagement` — UM shell and dashboard already built; this feature **modifies** them to match Figma Make aesthetics (two-band header, navy sidebar, breadcrumbs, bell, avatar dropdown, dashboard layout/widgets).
- **Design system**: `.specify/memory/design-system.md`. Assets: `frontend/src/assets/` (logo). **FRD**: `ref_docs/frd + ldm/` — permission-based visibility, roles.

---

## Summary

Update **only the User Management shell** and **User Management dashboard page** to replicate the Figma Make design. **Shell**: Two bands — (1) **Topbar**: logo, bell (notifications), avatar/user menu (name, email, role label, Sign Out); (2) **Subheader**: breadcrumbs + tenant selector dropdown (System Admin only). Navy sidebar with nav (Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs) by permission; "Back to Platform" → /platform; no Demo Mode. **Dashboard**: Layout and content structure (e.g. recent activity, system health, tenant overview) from Figma Make; data from existing 007 APIs; per-widget loading/error per spec. Selected tenant persisted for session (existing TenantScopeContext). Use Figma MCP get_design_context and get_screenshot; produce implementation note(s) for shell and dashboard. No changes to login, platform hub, or entity screens (tenants, users, groups, roles, permissions, audit logs).

---

## Technical Context

**Language/Version**: TypeScript (strict), Node 20 LTS (frontend runtime)  
**Primary Dependencies**: React 18+, Vite, TanStack Router, TanStack Query, Tailwind CSS, shadcn/ui, existing AuthContext, TenantScopeContext, generated API client (`frontend/src/client/`)  
**Storage**: N/A (frontend); session state from existing auth + tenant scope context; no new persistence  
**Testing**: Playwright E2E for shell/dashboard (optional in scope); manual: shell two-band layout, tenant selector, user menu, dashboard layout and data, design match to screenshot  
**Target Platform**: Web (modern browsers); Vite dev server; Dockerized frontend when stack is up  
**Project Type**: Web application (frontend-only; modifies existing 008 UM shell and dashboard)  
**Performance Goals**: Shell and dashboard layout visible; per-widget placeholders/skeletons until APIs resolve  
**Constraints**: Replicate Figma Make shell and dashboard; only UM shell and UM dashboard page changed; Principle XIV preserved; no new backend APIs  
**Scale/Scope**: One layout component (shell), one page (dashboard); routes unchanged; ~7 nav items; dashboard widgets per Figma Make

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| **I. Layered / API-First** | Pass | Frontend uses generated client for GET /users/me, GET /tenants, audit/health if used; no duplicate wrappers. |
| **II. Backend / Frontend separation** | Pass | Feature is frontend-only; data from existing 007 APIs. |
| **III. Async-first backend** | N/A | Frontend feature. |
| **IV. Type safety** | Pass | TypeScript strict; client types from OpenAPI. |
| **V. Folder structure** | Pass | Changes under `frontend/src/` (components/layout for shell, pages for dashboard); assets from `frontend/src/assets/`. |
| **VI. No monoliths** | Pass | Auth + TenantScope context; clear boundaries. |
| **VII. Docker** | Pass | No Docker change in this feature. |
| **VIII. Security** | Pass | Permission-based nav and tenant selector; no new auth; tokens via existing context. |
| **IX. Testing** | Pass | E2E for shell/dashboard can be added; run against backend when available. |
| **X. Backend data layer** | N/A | Frontend feature. |
| **XI. Code quality** | Pass | ESLint, Prettier, TypeScript strict; design system + Figma for UI. |
| **XII. SOC 2** | Pass | No new audit surface; existing APIs and auth. |
| **XIII. SpecKit alignment** | Pass | Spec is technology-agnostic; plan documents stack and design source. |
| **XIV. Frontend routes** | Pass | /usermanagement/* unchanged; Back to Platform → /platform. |
| **XV. Design & Figma** | Pass | Figma Make MainLayout + Dashboard as source of truth; get_design_context, get_screenshot during implement; implementation note(s) for shell and dashboard. |

**Result**: All applicable principles pass. No violations to record in Complexity Tracking.

---

## Project Structure

### Documentation (this feature)

```text
specs/013-um-shell-dashboard-figma/
├── plan.md              # This file
├── research.md          # Phase 0 (Figma shell/dashboard, two-band header, dashboard widgets)
├── data-model.md        # Phase 1 (UI state: shell, tenant scope, dashboard widgets)
├── quickstart.md        # Phase 1 (run and test UM shell + dashboard)
├── contracts/            # Phase 1 (API consumption for shell and dashboard)
│   └── um-shell-dashboard-api-consumption.md
└── tasks.md             # Created by /speckit.tasks (not by this command)
```

### Source Code (repository root)

This feature modifies only **frontend/** — User Management shell layout and dashboard page. No new routes; no changes to login, platform hub, or entity screens.

```text
frontend/
├── src/
│   ├── client/              # Existing; GET users/me, tenants, audit-logs, health (if used)
│   ├── components/          # Layout: UserManagementShell (topbar, subheader, sidebar, main)
│   │   └── layout/           # Topbar, Subheader, Sidebar, UserMenu (avatar dropdown), TenantSelector
│   ├── contexts/            # AuthContext, TenantScopeContext (existing; tenant persistence)
│   ├── pages/               # User Management dashboard page (e.g. DashboardPage or equivalent)
│   ├── routes/              # Unchanged: /usermanagement/* (shell wraps outlet)
│   └── assets/              # Logo per spec
└── tests/                   # Optional: Playwright E2E for shell + dashboard
```

**Structure decision**: Use existing `frontend/` layout (Principle V). Primary deliverables: refactor UserManagementShell into two-band header (topbar + subheader), navy sidebar, breadcrumbs, bell, avatar dropdown; update dashboard page to match Figma Make layout and widgets; reuse AuthContext and TenantScopeContext; no new backend; routes unchanged.

---

## Complexity Tracking

No constitution violations. Table left empty.

---

## Implementation Phases (recommended order)

### Phase 0: Research (complete when research.md is done)

- Resolve design-to-code approach: get_design_context + get_screenshot for MainLayout and Dashboard nodes; implementation note(s) for shell and dashboard (layout, colors, typography, spacing).
- Confirm two-band header: topbar (logo, bell, avatar), subheader (breadcrumbs, tenant selector).
- Confirm dashboard widget sources: Figma defines sections; data from existing APIs (audit, tenants, health if any); placeholders for sections without backend.
- Confirm tenant persistence: existing TenantScopeContext; selected tenant persists for session across UM navigation.

### Phase 1: Design (data-model.md, contracts/, quickstart.md)

- **data-model.md**: UI state for shell (topbar, subheader, sidebar, nav visibility), selected tenant (TenantScopeContext), dashboard widget state (loading, error, data per section).
- **contracts/um-shell-dashboard-api-consumption.md**: Endpoints consumed by shell (GET /users/me, GET /tenants) and dashboard (users/me, tenants, audit-logs, health if used); no new APIs.
- **quickstart.md**: How to run frontend, open UM module, validate shell and dashboard against Figma screenshots.

### Phase 2: Tasks (created by /speckit.tasks)

- Break plan into implementable tasks: get design context/screenshot for shell and dashboard; write implementation note(s); refactor shell (two-band, navy sidebar, breadcrumbs, bell, avatar dropdown, tenant selector in subheader); update dashboard page (layout, widgets, loading/error); wire to auth and 007 APIs; validate against screenshots.

---

## Post–Phase 1 Re-check

After Phase 1 design artifacts are written, re-verify Constitution Check: Principles I–XV still pass; folder structure and contracts align with plan. No new violations introduced.
