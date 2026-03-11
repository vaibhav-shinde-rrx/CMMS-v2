# Implementation Plan: Platform Hub — Figma Make Design Fidelity

**Branch**: `011-platform-hub-figma` | **Date**: 2026-03-11 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/011-platform-hub-figma/spec.md`

**References**:
- **Figma Make design**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`). **PlatformDashboard** screen (`src/app/pages/PlatformDashboard.tsx` in Make app) = source of truth. Use `get_design_context` and `get_screenshot` for the platform dashboard during implementation; screenshot = visual source of truth.
- **API contracts**: `specs/007-user-management-api/contracts/` (users-api.md, tenants-api.md, user-groups-api.md, roles-api.md, permissions-api.md, audit-logs-api.md); **request-schema updates**: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`. Hub consumes GET /api/v1/users/me and list endpoints (e.g. GET /api/v1/tenants) for metrics; implementation choice per spec.
- **FRD**: `ref_docs/frd + ldm/CMMS_User_Management_FRD.md` — platform hub behaviour, role-based visibility (System Admin, Tenant Admin).
- **Design system**: `.specify/memory/design-system.md`. Assets: `frontend/src/assets/`.
- **Pattern**: `ref_docs/speckit + figma mcp learnings/HOW_LOGIN_PHASE_010_WORKED.md` — replicate-not-adapt; implementation note; get_design_context + get_screenshot.
- **Frontend plan**: `ref_docs/prompts phase wise/frontend plans/01-platform-dashboard-figma-make.md`.

---

## Summary

Update **only the platform hub page** at route `/platform` to replicate the Figma Make **PlatformDashboard** layout and visuals. Deliverables: (1) four module cards in order — User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications; (2) quick stats row below the cards (layout, labels, styling per design); (3) permission-based behavior: User Management card shows real metrics and "Manage" for System Admin / Tenant Admin, "Coming Soon" for others; other three cards always "Coming Soon"; (4) greeting "Welcome back, {name}" from auth/users/me; (5) layout-first loading with placeholders until APIs resolve. Use Figma MCP get_design_context and get_screenshot; produce an implementation note (e.g. FIGMA_MAKE_PLATFORM_DASHBOARD_IMPLEMENTATION_NOTE.md) documenting layout, colors, typography, spacing, content order. Wire to existing auth context and 007 APIs (users/me, tenants or list totalCount per implementation choice). No changes to login, User Management shell, or entity screens.

---

## Technical Context

**Language/Version**: TypeScript (strict), Node 20 LTS (frontend runtime)  
**Primary Dependencies**: React 18+, Vite, TanStack Router, TanStack Query, Tailwind CSS, shadcn/ui, existing AuthContext, generated API client (`frontend/src/client/`)  
**Storage**: N/A (frontend); session state from existing auth context; no new persistence  
**Testing**: Playwright E2E for platform hub (optional in scope); manual: open /platform, assert four cards + quick stats, greeting, permission-based card content, design match to screenshot  
**Target Platform**: Web (modern browsers); Vite dev server; Dockerized frontend when stack is up  
**Project Type**: Web application (frontend-only; consumes existing 007 APIs)  
**Performance Goals**: Hub layout visible immediately with placeholders; real data filled when APIs resolve (typical &lt;2s under normal conditions)  
**Constraints**: Replicate Figma Make PlatformDashboard aesthetics; only /platform page changed; Principle XIV: platform hub at /platform, User Management entry at /usermanagement/dashboard (or equivalent)  
**Scale/Scope**: One page (platform hub): header + four cards + quick stats row; single route `/platform`; no new backend APIs

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| **I. Layered / API-First** | Pass | Frontend uses generated client for GET /users/me, GET /tenants (or list endpoints); no duplicate wrappers. |
| **II. Backend / Frontend separation** | Pass | Feature is frontend-only; metrics from existing 007 APIs. |
| **III. Async-first backend** | N/A | Frontend feature. |
| **IV. Type safety** | Pass | TypeScript strict; client types from OpenAPI. |
| **V. Folder structure** | Pass | Changes under `frontend/src/` (pages/ for platform hub, components if extracted); assets from `frontend/src/assets/`. |
| **VI. No monoliths** | Pass | Auth context + client; clear boundaries. |
| **VII. Docker** | Pass | No Docker change in this feature. |
| **VIII. Security** | Pass | Permission-based card content; no new auth; tokens via existing context. |
| **IX. Testing** | Pass | E2E for hub can be added; run against backend when available. |
| **X. Backend data layer** | N/A | Frontend feature. |
| **XI. Code quality** | Pass | ESLint, Prettier, TypeScript strict; design system + Figma for UI. |
| **XII. SOC 2** | Pass | No new audit surface; existing APIs and auth. |
| **XIII. SpecKit alignment** | Pass | Spec is technology-agnostic; plan documents stack and design source. |
| **XIV. Frontend routes** | Pass | Hub at `/platform`; User Management card links to /usermanagement/dashboard (or equivalent). |
| **XV. Design & Figma** | Pass | Figma Make PlatformDashboard as source of truth; get_design_context, get_screenshot during implement; implementation note pattern from 010. |

**Result**: All applicable principles pass. No violations to record in Complexity Tracking.

---

## Project Structure

### Documentation (this feature)

```text
specs/011-platform-hub-figma/
├── plan.md              # This file
├── research.md          # Phase 0 (design-to-code, 007 API consumption, loading)
├── data-model.md        # Phase 1 (UI state: cards, quick stats, user)
├── quickstart.md        # Phase 1 (run and test platform hub)
├── contracts/           # Phase 1 (API consumption reference)
│   └── platform-hub-api-consumption.md
└── tasks.md             # Created by /speckit.tasks (not by this command)
```

### Source Code (repository root)

This feature touches only **frontend/** (platform hub page and optional shared card/stat components).

```text
frontend/
├── src/
│   ├── client/              # Existing; GET users/me, tenants, etc.
│   ├── components/          # Optional: PlatformHubCard, QuickStatTile if extracted
│   ├── contexts/            # AuthContext (existing; user name, permissions)
│   ├── pages/               # Platform hub page (e.g. PlatformHubPage.tsx or equivalent at /platform)
│   ├── routes/              # TanStack Router: /platform (protected)
│   └── assets/              # Project logo per spec
└── tests/                   # Optional: Playwright E2E for /platform
```

**Structure decision**: Use existing `frontend/` layout (Principle V). Primary deliverable: one platform hub page component; reuse AuthContext and generated client; no new backend; route `/platform` already exists per spec.

---

## Complexity Tracking

No constitution violations. Table left empty.
