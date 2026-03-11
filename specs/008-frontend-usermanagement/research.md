# Research: 008-frontend-usermanagement

**Feature**: CMMS User Management Frontend (Login, Shell, Dashboard, Entity Screens)  
**Branch**: 008-frontend-usermanagement  
**Spec**: [spec.md](./spec.md)

All technical context is resolved from the constitution, spec, FRD, and 007 contracts. No NEEDS CLARIFICATION remained.

---

## 1. Stack and routing

**Decision**: Use the stack defined in the constitution: React 18+, TypeScript (strict), Vite, Tailwind CSS, shadcn/ui, **TanStack Router**, **TanStack Query**, generated API client (`frontend/src/client/` from `@hey-api/openapi-ts`). Routes follow Principle XIV: `/login`, `/platform`, `/usermanagement/*`.

**Rationale**: Constitution Stack & Deployment Reference and Principle V mandate this stack. TanStack Router provides type-safe routes and loaders; TanStack Query handles server state and caching for 007 APIs.

**Alternatives considered**: React Router — rejected; constitution specifies TanStack Router.

---

## 2. Design reference and Figma MCP

**Decision**: Use the Figma Make design (User-Management-Admin-Interface) as the layout and structure reference. During implementation, use Figma MCP **get_design_context** (primary) and **get_screenshot** for each major screen. Align to the project design system (`.specify/memory/design-system.md`) for tokens (colors, typography); Figma sidebar navy `#0d1f3c` maps to design-system primary; Coming Soon treatment (grey button + pill/badge) matches Figma Make. Logo and assets from `ref_docs/svg/` (e.g. perceptiv.svg, perceptiv-icon.svg), copied or referenced under `frontend/src/assets/` or equivalent.

**Rationale**: Spec and FRONTEND_FIGMA_ALIGNMENT.md require layout/structure from Figma; Principle XV and the alignment doc specify which MCP tools to use and when.

**References**: [Figma Make design](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) — fileKey `v8mznlVYCEG66BxD6UVqK2`, nodeId `0:1` (or per-screen). FIGMA_MAKE_DESIGN_INVENTORY.md; FRONTEND_FIGMA_ALIGNMENT.md §6.

---

## 3. Auth and current user

**Decision**: Login: POST /api/v1/auth/login with email and password; store access_token in memory (e.g. React state or context); set Bearer on the generated API client for all subsequent requests. User identity and permissions: GET /api/v1/users/me (after login or on app load when token present). Role label derived from backend (e.g. is_system_user + permissions). No mock user DB; no demo credentials in production UI. Logout: POST /api/v1/auth/logout (optional body with refresh_token), clear in-memory token, redirect to /login.

**Rationale**: Spec FR-002, FR-019; FRD §5.0; 006 auth and 007 APIs are backend dependencies.

**Alternatives considered**: Storing token in localStorage — acceptable for implementation detail; spec says "in memory" to avoid prescribing storage; sessionStorage or memory-only are both valid.

---

## 4. Platform hub and module visibility

**Decision**: Post-login redirect to `/platform`. Platform hub shows four module cards per Figma Make: User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications. User Management card visible only to System Admin and Tenant Admin (with "Manage" and real metrics from API or derived counts). The other three cards shown to all users with "Coming Soon" treatment per Figma Make (grey button + "Coming Soon" pill/badge). Standard Users who hit /usermanagement (e.g. via URL) are redirected to /platform or shown 403; they do not see User Management UI.

**Rationale**: Spec clarifications and FR-007, FR-008; Figma Make PlatformDashboard layout.

---

## 5. API client and 007 contracts

**Decision**: Consume all backend APIs via the generated client in `frontend/src/client/`. No hand-written wrappers for the same endpoints. Request/response shapes and error bodies (errorCode, message) follow `specs/007-user-management-api/contracts/`. Apply `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`: on PUT and PATCH status, send **updatedAt** from last GET or **null** if the entity was never updated (GET returned null for updatedAt).

**Rationale**: Constitution Principle I (API-first, generated client); spec FR-018; 007 contracts and subspec contract-updates.

---

## 6. Permission-based UI

**Decision**: Nav and screen visibility driven by effective permissions from GET /api/v1/users/me (e.g. TENANT_VIEW, USER_CREATE, ROLE_VIEW). Hide or disable nav entries and actions for which the user lacks permission. If the user reaches a route without permission (e.g. direct URL), show forbidden state or call API and display 403 with structured errorCode and message. Permission matrix (Permissions screen) and User Management module access: System Admin only (and User Management module: System Admin + Tenant Admin per spec).

**Rationale**: FRD §5.1–5.5 actors and permission keys; spec FR-008, FR-016.

---

## 7. FRD and LDM references

**Decision**: Screen behaviour and permission keys follow **ref_docs/CMMS_User_Management_FRD.md** (§5.0 login, §5.1 Tenant, §5.2 User, §5.3 User Group, §5.4 Role, §5.5 Permission, §5.6 Audit). List/detail payloads and field names align with the LDM and 007 API contracts. Audit list displays ActionType as returned by the API (canonical LDM values, e.g. TENANT_CREATE, USER_ACTIVATE). No client-side remapping of action type labels unless product explicitly requests it.

**Rationale**: Spec Assumptions and FR-018; user requested references to FRD and LDM in the plan.

**References**: `ref_docs/CMMS_User_Management_FRD.md`, `ref_docs/CMMS – User Management Module – FRD 1.pdf`, `ref_docs/Logical_Data_Model.md`, `ref_docs/Logical+Data+Model 1.pdf`.
