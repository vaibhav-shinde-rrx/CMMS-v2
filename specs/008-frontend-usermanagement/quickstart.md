# Quickstart: 008-frontend-usermanagement

**Feature**: CMMS User Management Frontend (Login, Shell, Dashboard, Entity Screens)  
**Branch**: 008-frontend-usermanagement  
**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

## Prerequisites

- **Backend**: 006 (auth) and 007 (User Management APIs) implemented and running. Backend must expose POST /api/v1/auth/login, GET /api/v1/users/me, and all 007 entity endpoints.
- **Frontend scaffold**: Existing `frontend/` with Vite, React, TypeScript, Tailwind, shadcn/ui, TanStack Router, TanStack Query (per constitution).
- **Generated client**: Run `./scripts/generate-client.sh` (or `.ps1` on Windows) after backend is up so `frontend/src/client/` is populated from OpenAPI.

## Environment variables and token storage

- **No `.env` required for the frontend** for normal runs. The app uses a relative API base (`/api`), which is proxied by Vite in development and by nginx in Docker to the backend.
- **Token storage**: The JWT from `POST /api/v1/auth/login` is stored in the browser under the key `cmms_access_token` (see `frontend/src/contexts/AuthContext.tsx`). This is a constant, not an env variable; it is used only for `sessionStorage` so the token survives page reloads.
- **Optional**: If you need an absolute API URL (e.g. for a different backend), you could introduce `VITE_API_BASE_URL` and set the client base in `frontend/src/lib/api-client.ts` from `import.meta.env.VITE_API_BASE_URL`.

## Run locally

1. **Start backend** (if using Docker):  
   `docker compose up -d backend`  
   Or run backend locally: `cd backend && uv run fastapi dev`.

2. **Install and run frontend**:  
   `cd frontend && npm install && npm run dev`  
   Frontend typically at `http://localhost:5173`.

3. **Login**: Open `/login`, use credentials for a user that exists in the backend (e.g. System Admin or Tenant Admin). After login you are redirected to `/platform`. Click **User Management** to open the User Management module.

## Key paths

| What | Where |
|------|--------|
| Spec | `specs/008-frontend-usermanagement/spec.md` |
| Plan | `specs/008-frontend-usermanagement/plan.md` |
| Routes contract | `specs/008-frontend-usermanagement/contracts/frontend-routes.md` |
| API dependencies | `specs/008-frontend-usermanagement/contracts/api-dependencies.md` |
| Data / state | `specs/008-frontend-usermanagement/data-model.md` |
| Design reference | [Figma Make](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`) |
| Alignment doc | Project root `FRONTEND_FIGMA_ALIGNMENT.md` |
| Design system | `.specify/memory/design-system.md` |
| Logo assets | `ref_docs/svg/` (e.g. perceptiv.svg, perceptiv-icon.svg) — copy to `frontend/src/assets/` or equivalent |
| 007 API contracts | `specs/007-user-management-api/contracts/` |
| UpdatedAt handling | `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md` |
| FRD | `ref_docs/CMMS_User_Management_FRD.md`, `ref_docs/CMMS – User Management Module – FRD 1.pdf` |
| LDM | `ref_docs/Logical_Data_Model.md`, `ref_docs/Logical+Data+Model 1.pdf` |

## Implementer checklist

- [ ] Auth: login → token in memory → Bearer on client; GET /users/me for identity and permissions.
- [ ] Post-login redirect to `/platform`; platform hub shows four cards (User Management for admins only; three Coming Soon for all).
- [ ] User Management module: route guard so only System Admin and Tenant Admin can access `/usermanagement/*`.
- [ ] Shell: navy sidebar, header, breadcrumbs, tenant selector (System Admin), user menu, Back to Platform; nav items by permission.
- [ ] All entity list/detail/create/edit/status screens wired to 007 APIs via generated client; updatedAt sent on update/status (or null).
- [ ] Errors: display structured errorCode and message for 400, 403, 409.
- [ ] No mock data; remove any existing mockData or MOCK_USER_DB.
- [ ] Figma MCP: use get_design_context and get_screenshot when building each screen; align Coming Soon to Figma Make.
