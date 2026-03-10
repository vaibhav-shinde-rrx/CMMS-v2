# Frontend–Figma alignment: what we understood and what we’ll do

This document summarizes what was learned from the **Figma Make** design (User-Management-Admin-Interface) using **Figma MCP** (get_design_context and source resources), how the frontend will be built, and **gaps between the design and FRD/LDM** that we will resolve with our own auth and APIs. It also states **route structure**, **branding**, **when to use this doc in the Speckit flow**, and **which Figma MCP tools** to use.

**Figma design:** https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface  
**fileKey:** `v8mznlVYCEG66BxD6UVqK2` · **nodeId:** `0:1` (root; per-screen when available).

**Constitution:** Route and design rules are in `.specify/memory/constitution.md` — Principle XIV (Frontend Route & Module Convention), Principle XV (Design & Figma Usage).

---

## 1. What we got from Figma MCP

### 1.1 Design and code structure

- **get_design_context** (fileKey + nodeId) returned resource links for the full Figma Make app: source files, UI components, and images.
- **Source files** include:
  - **App/routing:** `App.tsx`, `routes.tsx` — React Router with `/login`, `/platform`, `/` (protected) with MainLayout, and nested routes for Dashboard, Tenants, Users, Groups, Roles, Permissions, Audit Logs.
  - **Auth:** `LoginPage.tsx` (email + password form only; no role or user-type selector), `AuthContext.tsx` (mock user DB and role per user).
  - **Layout:** `MainLayout.tsx` (navy sidebar, header, breadcrumbs, tenant dropdown for System Admin, user menu, “Demo Mode” toggle, “Back to Platform”), `PlatformLayout.tsx`, `ProtectedRoute.tsx`.
  - **Pages:** Dashboard, TenantList/Form/Details, UserList/Form/Details, GroupList/Form/Details, RoleList/Form/Details, PermissionMatrix, AuditLogs, PlatformDashboard.
  - **Shared:** TenantDrawer, UserDrawer, GroupDrawer, RoleDrawer, CreateTenantModal, CreateUserModal, CreateGroupModal, CreateRolePanel, DataTable, PageHeader, StatusBadge, ConfirmModal, ErrorBanner, FormField, MultiSelect, Logo.
  - **Data:** `mockData.ts` — tenants, users, userGroups, roles, modulePermissions, auditLogs; mock permission derivation.
  - **UI:** shadcn-style components (button, input, card, table, dialog, etc.) and theme (e.g. #0d1f3c, #22c55e).

### 1.2 Login and auth in the design

- **LoginPage:** Email and password only; “Sign In” submits to `login(email, password)`. No dropdown or selector for “user type” or “role.” A **demo credentials** box lists three test accounts (admin@perceptiv.io, john.smith@acme.com, mike.johnson@acme.com) with passwords.
- **AuthContext:** Mock `MOCK_USER_DB`: each record has email, password, and a user object with `role` (`system_admin` | `tenant_admin` | `user`), `roleLabel`, `tenantId`, `tenantName`, etc. So in the design, **who you are (and your authority) is determined by which email/password you use**, not by a switcher. There is **no “switch user” control** on the login screen.

### 1.3 Shell and nav

- **MainLayout:** Top bar (logo, “User Management” subtitle), sidebar (Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs), breadcrumbs, and on the right: tenant dropdown (System Admin only), role badge, user avatar/menu (Profile, Settings, Sign Out). Sidebar also has “Demo Mode” toggle and “Back to Platform” link.
- **Tenant dropdown:** System Admin can choose among tenants (mock `ALL_TENANTS`); Tenant Admin sees fixed tenant name. This aligns with FRD (System Admin can operate in tenant context).

### 1.4 Screens and entities

- Design covers **Tenants, Users, User Groups, Roles, Permissions (matrix), Audit Logs** — matching FRD §5.1–5.5 and the 007 API scope.
- Mock data shape (tenantId, tenantName, groupIds, roleIds, permissionIds, isActive, etc.) is broadly aligned with LDM and 007 contracts; field names and nesting will be aligned to the real API responses.

---

## 2. What we will do

- **Single frontend phase:** One Phase 5 (see `ref_docs/prompts phase wise/05-phase-5-frontend-login-and-user-management-from-figma.md`): login, shell, and all User Management screens from the Figma design, wired to our backend.
- **Own auth only:** Login stays **email + password only**. No user switcher, no role selector at login. User identity and authority (System Admin, Tenant Admin, User) come from:
  - **POST /api/v1/auth/login** → JWT (claims: sub, email, tenant_id, is_system_user, permissions, etc.).
  - **GET /api/v1/users/me** → full user and effective permissions.
  - Role label in the UI is derived from `is_system_user` and permissions (e.g. “System Admin”, “Tenant Admin”, “User”).
- **Replace all mock data:** Remove `mockData.ts` and `MOCK_USER_DB`; use the **generated API client** for tenants, users, user-groups, roles, permissions, audit-logs. List/create/update/status flows call the 007 APIs; pagination, filters, and error handling per FRD and contracts.
- **Keep layout and components from Figma:** Use Figma MCP (get_design_context, get_screenshot) during specify/implement to match layout, shell, and components; adapt to our stack (Vite, React, TanStack Router/Query, shadcn/ui) and theme.
- **Permission-based UI:** Nav and actions follow FRD permission keys (TENANT_VIEW, USER_CREATE, etc.); 403/404/409/400 from API are shown with structured errorCode and message.

---

### 2.1 Route structure (constitution Principle XIV)

The app is part of a larger CMMS platform. Routes MUST use a **module prefix**:

- **Platform hub:** `/platform` — landing page with module entry points (e.g. card “User Management”, future “Asset Management”). This is the target for “Back to Platform” when inside a module.
- **User Management module:** `/usermanagement` (or `/usermanagement/dashboard`) for the module root; entity routes under the same prefix, e.g. `/usermanagement/tenants`, `/usermanagement/users`, `/usermanagement/groups`, `/usermanagement/roles`, `/usermanagement/permissions`, `/usermanagement/audit-logs`.
- **Login:** `/login` (public); after login, redirect to `/usermanagement/dashboard` (or `/usermanagement`), not to a bare `/` or `/dashboard` at the top level.
- **Future modules:** Same pattern (e.g. `/assets/...`, `/workorders/...`).

---

### 2.2 Branding (assets)

Use **logo and assets from `ref_docs/svg/`**: e.g. `perceptiv.svg` (full wordmark), `perceptiv-icon.svg` (icon). Do not hardcode “Perceptiv” or design-only text in the UI; reference the SVGs so branding can be swapped for CMMS/project name. See gaps table (§3) for the Branding row.

---

## 3. Gaps and deviations (design vs FRD/LDM)

| Area | Design | FRD/LDM / our choice | Action |
|------|--------|------------------------|--------|
| **Login** | Email + password; demo credentials box with multiple test accounts | Own auth only; no “switching users” or choosing role at login; authority from backend | Keep email+password only. Remove or restrict to dev-only the **demo credentials** box. No role/user-type selector. |
| **Sign up** | “Sign up” link on login | FRD: users created by admins; no self-signup | Remove “Sign up” or replace with “Contact your administrator”. |
| **Auth source** | AuthContext with MOCK_USER_DB and hardcoded roles | JWT from POST /api/v1/auth/login; user/permissions from GET /api/v1/users/me | Replace AuthContext: login() → API; user and roleLabel from token + /users/me. |
| **Demo Mode** | Sidebar “Demo Mode” toggle | No demo mode in production; no switching context by toggle | Remove “Demo Mode” toggle from shell. |
| **Tenant selector** | System Admin can pick tenant from dropdown; mock ALL_TENANTS | FRD: System Admin can list/manage across tenants; optional tenantId on list APIs | Keep tenant dropdown for System Admin; populate from GET /api/v1/tenants. |
| **Back to Platform** | “Back to Platform” in sidebar → /platform | App will be part of larger CMMS platform (constitution Principle XIV) | **Keep.** Platform hub at `/platform`; User Management under `/usermanagement/...`. Post-login redirect to `/usermanagement/dashboard` (or `/usermanagement`). "Back to Platform" links to `/platform`. |
| **Data source** | mockData.ts and in-memory mock users | LDM and 007 API contracts | Remove mocks; all data from generated client and 007 APIs. |
| **Audit action types** | Mock uses e.g. USER_CREATED, USER_STATUS_CHANGED, GROUP_UPDATED | LDM canonical: USER_CREATE, USER_ACTIVATE, GROUP_UPDATE, etc. | Backend already uses canonical values; frontend displays what API returns. |
| **Branding** | “Perceptiv”, “Intelligent Asset Monitoring” on login left panel | Use project branding assets | Keep layout; use **logo/assets from `ref_docs/svg/`** (`perceptiv.svg` wordmark, `perceptiv-icon.svg` icon). Do not hardcode design-only branding; use SVGs from that folder so branding can be swapped for CMMS/project name. |

---

## 4. Alignment summary

- **FRD §5.0 (login):** Login with email and password only; JWT; generic 401; no account-status disclosure — **aligned** once we wire to POST /auth/login and remove demo box (or make it dev-only).
- **FRD §5.1–5.5 (screens and permissions):** Design has the same entity set and nav; we enforce permission-based visibility and use 007 APIs — **aligned**.
- **LDM:** Field names and relationships in the design mocks are close to LDM; we will use API response shapes from 007 contracts — **aligned**.
- **No user switcher / no role at login:** Design already has no such control; we keep it that way and derive authority from backend — **aligned**.

This file is the **context and gap summary** for the single Phase 5 frontend spec and implementation. The canonical plan is `ref_docs/prompts phase wise/05-phase-5-frontend-login-and-user-management-from-figma.md`.

---

## 5. When to use this doc in the Speckit flow

| Step | Use this doc? | How |
|------|----------------|-----|
| **Specify** | **Yes** | So the spec reflects route structure (/platform, /usermanagement/...), branding (ref_docs/svg), auth and gap decisions (no demo mode, Back to Platform kept). Reference it in the Phase 5 prompt or attach it. |
| **Clarify** | Optional | If questions arise about Back to Platform, routes, or branding, point to this doc and the gaps table. |
| **Plan** | Optional | Plan can reference it for route and screen ordering (platform hub vs module routes). |
| **Tasks** | Optional | Tasks can reference it for route paths and branding asset paths. |
| **Implement** | **Yes** | So the implementer applies route structure, uses SVGs from ref_docs/svg, keeps “Back to Platform”, and follows the gap resolutions. Keep it available (e.g. @-mention or in context) when building login, shell, and module routes. |

---

## 6. Figma MCP tools: when to use which

Use these when implementing from a Figma Make (or Figma design) file. Constitution Principle XV applies.

| Tool | When to use | Notes |
|------|--------------|-------|
| **get_design_context** | **Primary** for layout, structure, spacing, colors, typography | Pass fileKey + nodeId (e.g. root `0:1` or per-screen node). Use during Specify (to describe screens) and Implement (to build each screen). For Figma Make, this may return source file links; use them for code reference. |
| **get_screenshot** | Visual reference for a node | Same fileKey + nodeId. Use during Implement to validate layout and compare with built UI. |
| **get_metadata** | When you need the node tree (parent/child IDs) | Useful when the design is complex or get_design_context is truncated. **Note:** Some Figma Make files may not support get_metadata; prefer get_design_context for structure. |
| **get_variable_defs** | When syncing design tokens (colors, spacing) to the project | Optional; use if the design uses Figma variables and you want to align the design system or theme. |
| **get_code** | When the Figma MCP exposes code generation for a node | If available, use as reference; adapt to project stack and replace mock data with API client. |
| **create_design_system_rules** | Optional: encoding design system rules from Figma | Use when you want to formalize rules (e.g. spacing scale, component usage) in the project. |
| **get_code_connect_map**, **add_code_connect_map**, **get_code_connect_suggestions** | Optional: linking Figma components to codebase components (Code Connect) | Use when maintaining a design system and want Figma ↔ code linkage. Not required for Phase 5 implementation from Figma Make. |
| **get_figjam**, **generate_diagram** | Not needed for UI implementation from a design file | Use only if the task involves FigJam boards or diagram generation. |
| **whoami** | Optional: verify MCP connection / Figma identity | Use to confirm the Figma MCP is connected before calling other tools. |
