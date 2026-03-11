# Implementation Plan: CMMS Login / Landing Page Only

**Branch**: `010-login-landing` | **Date**: 2026-03-10 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/010-login-landing/spec.md`

**References**:
- **Design**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`). Login frame = source of truth; use `get_design_context` and `get_screenshot` for the login frame during implementation.
- **Auth API**: `specs/006-own-auth-authorization/contracts/auth-api.md` (POST /api/v1/auth/login).
- **007 API contracts**: `specs/007-user-management-api/contracts/`; `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md` (for context; login does not use 007 CRUD).
- **FRD**: `ref_docs/CMMS_User_Management_FRD.md`, `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§5.0).
- **Design system**: `.specify/memory/design-system.md`. Branding assets: `ref_docs/svg/` (e.g. `perceptiv.svg`, `perceptiv-icon.svg`).

---

## Summary

Implement a **single login/landing page** that replicates the Figma Make login design (layout, spacing, typography, visual hierarchy, responsive behavior: left panel visible on large viewports, hidden on small). Allowed changes from design: (1) remove demo credentials box, (2) replace "Sign up" with plain text "Contact your administrator" (no link), (3) wire form to POST /api/v1/auth/login, store access_token and refresh_token when returned (per existing auth context behavior), redirect to `/platform` on success, (4) use existing stack (Vite, React, TanStack Router, Tailwind, shadcn/ui) and existing auth context/API client, (5) use logos from `ref_docs/svg/`. Show loading state during login request; generic error message on failure; redirect authenticated users visiting /login to `/platform`. No platform hub, shell, dashboard, or other screens in this feature.

---

## Technical Context

**Language/Version**: TypeScript (strict), Node 20 LTS (frontend runtime)  
**Primary Dependencies**: React 18+, Vite, TanStack Router, Tailwind CSS, shadcn/ui (if present), existing `@/client/auth` and `@/lib/api-client`, AuthContext  
**Storage**: N/A (frontend); session state: access_token (and refresh_token when returned) per existing auth context storage (e.g. sessionStorage)  
**Testing**: Playwright E2E for login flow (optional in this feature scope); manual or E2E: load login page, submit valid/invalid credentials, assert redirect and error message  
**Target Platform**: Web (modern browsers); Vite dev server; Dockerized frontend when stack is up  
**Project Type**: Web application (frontend-only; backend auth exists per 006)  
**Performance Goals**: Login form interactive quickly; redirect to /platform within typical web response (e.g. &lt;5s under normal conditions per spec)  
**Constraints**: No new auth mechanism; no platform hub/shell/dashboard; design fidelity from Figma Make login frame; Principle XIV: redirect to `/platform`  
**Scale/Scope**: One login page (two-panel layout: left marketing, right form); single route `/login`; no other screens

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| **I. Layered / API-First** | Pass | Frontend uses generated client (`frontend/src/client/auth.ts`) for POST /auth/login; no duplicate wrappers. |
| **II. Backend / Frontend separation** | Pass | Feature is frontend-only; auth logic remains in backend. |
| **III. Async-first backend** | N/A | Frontend feature. |
| **IV. Type safety** | Pass | TypeScript strict; client types from OpenAPI / existing types. |
| **V. Folder structure** | Pass | Changes under `frontend/src/` (pages/LoginPage, components, routes); assets from `ref_docs/svg/`. |
| **VI. No monoliths** | Pass | Auth context + client; clear boundaries. |
| **VII. Docker** | Pass | No Docker change in this feature. |
| **VIII. Security** | Pass | Token in memory/sessionStorage; generic 401 message; no secrets in UI. |
| **IX. Testing** | Pass | E2E for login flow can be added; run against backend when available. |
| **X. Backend data layer** | N/A | Frontend feature. |
| **XI. Code quality** | Pass | ESLint, Prettier, TypeScript strict; design system + Figma for UI. |
| **XII. SOC 2** | Pass | Auth events logged by backend; frontend does not log credentials. |
| **XIII. SpecKit alignment** | Pass | Spec is technology-agnostic; plan documents stack and design source. |
| **XIV. Frontend routes** | Pass | Login at `/login`; redirect to `/platform` (fixed); no module routes in scope. |
| **XV. Design & Figma** | Pass | Figma Make login frame as source of truth; get_design_context, get_screenshot during implement; design system in `.specify/memory/design-system.md`. |

**Result**: All applicable principles pass. No violations to record in Complexity Tracking.

---

## Project Structure

### Documentation (this feature)

```text
specs/010-login-landing/
├── plan.md              # This file
├── research.md          # Phase 0 (design-to-code, auth context, tokens)
├── data-model.md        # Phase 1 (client state only)
├── quickstart.md        # Phase 1 (run and test login)
├── contracts/
│   └── auth-login-reference.md   # Reference to 006 auth contract; no new API
└── tasks.md             # Created by /speckit.tasks (not by this command)
```

### Source Code (repository root)

This feature touches only **frontend/** and optionally **ref_docs/svg/** (read-only assets).

```text
frontend/
├── src/
│   ├── client/              # Existing; auth.login(), types TokenResponse
│   ├── components/          # Optional: shared login form or layout pieces if extracted
│   ├── contexts/            # AuthContext (use existing; extend token storage if needed for refresh_token)
│   ├── lib/                 # api-client (existing)
│   ├── pages/               # LoginPage.tsx — replace or refine to match Figma Make design
│   ├── routes/              # TanStack Router: /login (public), redirect if authenticated → /platform
│   └── assets/              # Use or reference ref_docs/svg (e.g. perceptiv.svg, perceptiv-icon.svg)
├── public/                 # Optional copy of logos if served from here
└── tests/                  # Optional: Playwright E2E for login flow
```

**Structure decision**: Use existing `frontend/` layout (Principle V). Primary deliverable: one login page component and route; reuse AuthContext and client; no new backend or new routes beyond `/login` and redirect to `/platform`.

---

## Complexity Tracking

No constitution violations. Table left empty.

---

## Implementation Phases (recommended order)

### Phase 0: Research

- **Design-to-code**: Use Figma MCP `get_design_context` and `get_screenshot` for the login frame (Figma Make fileKey `v8mznlVYCEG66BxD6UVqK2`; nodeId from Make file root or login frame). Replicate layout and visuals; left panel visible on large viewports, hidden on small (match design breakpoint, e.g. `lg`).
- **Auth context**: Confirm existing login flow stores access_token; extend to store refresh_token when API returns it (per spec); redirect to `/platform` on success.
- **Branding**: Use `ref_docs/svg/perceptiv.svg` and `perceptiv-icon.svg`; ensure they are available to the frontend build (e.g. under `frontend/src/assets/` or `public/`).

**Output**: `research.md` with decisions and rationale.

### Phase 1: Design & Contracts

- **Data model**: Client-side only — form state (email, password, loading, error), session (tokens) via AuthContext. No new server entities.
- **Contracts**: No new API. Document dependency on 006 auth contract (POST /api/v1/auth/login) in `contracts/auth-login-reference.md`.
- **Quickstart**: How to run the app, open /login, and verify design and login flow.

**Output**: `data-model.md`, `contracts/auth-login-reference.md`, `quickstart.md`.

### Phase 2: Implementation (tasks)

- **Tasks**: Created by `/speckit.tasks`. Suggested high-level: (1) Obtain Figma Make login frame design context/screenshot; (2) Implement or refactor LoginPage to match design (two panels, responsive, no demo box, "Contact your administrator"); (3) Wire form to auth context login; store tokens; redirect to /platform; (4) Add loading state and generic error message; (5) Route guard: authenticated user on /login → redirect to /platform; (6) Use logos from ref_docs/svg; (7) Optional E2E test for login.

**Output**: `tasks.md` (from /speckit.tasks).
