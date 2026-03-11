# Quickstart: 011-platform-hub-figma

**Feature**: Platform Hub — Figma Make Design Fidelity  
**Branch**: `011-platform-hub-figma`

## Run the app

1. **Backend** (required for users/me and metrics APIs):
   ```bash
   cd backend && uv sync && uv run fastapi dev
   ```
   Or with Docker: `docker compose up -d backend` (if stack is configured).

2. **Frontend**:
   ```bash
   cd frontend && npm install && npm run dev
   ```
   Default: http://localhost:5173 (or per Vite config).

3. **Log in** (if not already), then open: http://localhost:5173/platform

## Verify the platform hub

- **Design**: Compare the page to the Figma Make PlatformDashboard ([User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface)). Use Figma MCP `get_design_context` (fileKey `v8mznlVYCEG66BxD6UVqK2`, nodeId `0:1`) and `get_screenshot` for the platform dashboard as visual reference. Layout, spacing, typography, card style, and quick stats row should match.
- **Content**: Four cards in order — User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications; quick stats row below with Active Tenants, Total Users, User Groups, Active Roles (or labels per design).
- **Greeting**: "Welcome back, {name}" using current user's name from auth/users/me.
- **Permission**: As System Admin or Tenant Admin, User Management card shows real metrics and "Manage" linking to /usermanagement/dashboard; as user without that permission, User Management card shows "Coming Soon". Other three cards always "Coming Soon".
- **Loading**: Full layout with placeholders (e.g. "Welcome back, …", "0" or skeleton) until APIs resolve; no full-page spinner.
- **Scope**: Only the platform hub page is changed; login, shell, and entity screens (tenants, users, groups, roles, permissions, audit) are unchanged.

## Key references

| Artifact | Path |
|----------|------|
| Spec | [spec.md](./spec.md) |
| Plan | [plan.md](./plan.md) |
| Research | [research.md](./research.md) |
| API consumption | [contracts/platform-hub-api-consumption.md](./contracts/platform-hub-api-consumption.md) |
| 007 contracts | [specs/007-user-management-api/contracts/](../007-user-management-api/contracts/) |
| Contract updates | [specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md](../007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md) |
| Figma Make design | https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface |
| Design system | `.specify/memory/design-system.md` |
| 010 pattern | `ref_docs/speckit + figma mcp learnings/HOW_LOGIN_PHASE_010_WORKED.md` |

## E2E (optional)

If Playwright is configured and backend is up:

```bash
cd frontend && npx playwright test
```

Add or run a test that: loads /platform (authenticated), asserts four cards + quick stats row, greeting contains user name, and (as permitted user) User Management card has "Manage" and navigates to User Management.
