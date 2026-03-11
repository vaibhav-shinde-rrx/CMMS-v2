# Quickstart: 013-um-shell-dashboard-figma

**Feature**: User Management Shell and Dashboard — Figma Make Alignment  
**Branch**: `013-um-shell-dashboard-figma`

## Purpose

Get the frontend running and validate the **User Management shell** and **User Management dashboard** against the Figma Make design. This feature modifies only the UM shell (two-band header, navy sidebar, breadcrumbs, tenant selector, user menu) and the UM dashboard page; login, platform hub, and entity screens are unchanged.

---

## Prerequisites

- Node 20 LTS; npm.
- Backend and 007 APIs available (e.g. `docker compose up backend` or local backend with auth and user-management endpoints).
- Figma Make design reference: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`). Use **get_design_context** and **get_screenshot** for MainLayout (shell) and Dashboard during implementation.

---

## Run frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` (or the URL Vite prints). Ensure the backend is reachable (e.g. proxy or env for API base URL).

---

## Validate shell and dashboard

1. **Login** as a user with User Management access (System Admin or Tenant Admin). Post-login redirect should go to `/platform`.
2. **Platform hub**: Click the User Management card to enter the User Management module (e.g. `/usermanagement/dashboard`).
3. **Shell**:
   - **Topbar**: logo (from project assets), bell icon, avatar. Click avatar → user menu shows name, email, role label, Sign Out.
   - **Subheader**: breadcrumbs (e.g. User Management > Dashboard), tenant selector dropdown (System Admin only; populated from GET /api/v1/tenants).
   - **Sidebar**: navy styling; nav entries (Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs) by permission; "Back to Platform" → `/platform`. No "Demo Mode" toggle.
4. **Dashboard**: Layout and content structure (e.g. recent activity, system health, tenant overview) match Figma Make; data from existing APIs; per-widget loading/error per spec.
5. **Tenant selector** (System Admin): Select a tenant; navigate to Tenants or Users; confirm list is scoped to selected tenant (session persistence).
6. **Sign Out**: User menu → Sign Out → session cleared, redirect to login.

---

## Key references

| Artifact | Path |
|----------|------|
| Spec | `specs/013-um-shell-dashboard-figma/spec.md` |
| Plan | `specs/013-um-shell-dashboard-figma/plan.md` |
| Research | `specs/013-um-shell-dashboard-figma/research.md` |
| Data model (UI state) | `specs/013-um-shell-dashboard-figma/data-model.md` |
| API consumption | `specs/013-um-shell-dashboard-figma/contracts/um-shell-dashboard-api-consumption.md` |
| 007 API contracts | `specs/007-user-management-api/contracts/` |
| updatedAt rules | `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md` |
| Design system | `.specify/memory/design-system.md` |
| Existing UM shell (to modify) | `frontend/src/components/layout/UserManagementShell.tsx` |

---

## Implementation notes

After running **get_design_context** and **get_screenshot** for the shell and dashboard, produce implementation note(s) (e.g. `FIGMA_MAKE_UM_SHELL_IMPLEMENTATION_NOTE.md`, `FIGMA_MAKE_UM_DASHBOARD_IMPLEMENTATION_NOTE.md`) in the feature spec dir or project root, documenting layout, colors, typography, spacing, and content order so implementers replicate the UI. Validate the built shell and dashboard side-by-side with the Figma screenshots.
