# Phase 5a — Frontend: Login & Shell

**Feature:** React SPA with own login (email + password → POST /api/v1/auth/login), JWT in memory, shell layout per design system (e.g. 240px navy sidebar, 56px header), protected dashboard showing current user and permissions via GET /api/v1/users/me. Auto-generated API client from backend OpenAPI. No CRUD UI yet.

**Dependencies:** Phase 3 done (login API, JWT, GET /users/me). Phase 1 frontend scaffold in place.

**Output artifacts:** `.specify/specs/005a-frontend-login-shell/spec.md`, `plan.md`, `tasks.md`.

**Reference:** Constitution (Principle V). **Design system:** `.specify/memory/design-system.md` if present (e.g. navy #0A2240, green #4CAF50, 240px sidebar, 56px header). FRD optional for permission visibility.

---

## Input reference

| Step    | FRD | Data model | Constitution | Design system | Figma | Other |
|---------|-----|------------|--------------|---------------|-------|-------|
| Specify | Optional (permission UI) | No | **Yes** | **Yes** | No | — |
| Clarify | Optional | No | Yes | Yes (if UI) | No | **Spec** |
| Plan    | No | No | **Yes** | **Yes** | No | **Spec** |
| Tasks   | No | No | Optional | Optional | No | **Spec**, **Plan** |
| Implement | No | No | No | **Yes** (reference) | No | **Tasks**, **Spec** |

---

## Step 1: Specify

**Command:** `/speckit.specify`  
**When:** After Phase 3. Ensure design system is available (create `.specify/memory/design-system.md` if missing).

**Prompt to paste:**

> /speckit.specify
>
> I am building the frontend login flow and shell for the CMMS platform. The constitution is at `.specify/memory/constitution.md`; the design system at `.specify/memory/design-system.md` (e.g. navy #0A2240, green #4CAF50, 240px sidebar, 56px header) — read both and align with Principle V and the design system. Phase 3 is done: POST /api/v1/auth/login (email + password → JWT) and GET /api/v1/users/me (Bearer → user and permissions). No Okta.
>
> ### What I'm Building
>
> **1. Stack**  
> Vite + React 18 + TypeScript strict. Tailwind CSS + shadcn/ui themed to design system. TanStack Router and TanStack Query.
>
> **2. Routing**  
> Public: login page (e.g. /login). Protected: e.g. /dashboard. Unauthenticated users redirect to /login.
>
> **3. Auth**  
> useAuth (or equivalent): login form (email, password) → POST /api/v1/auth/login → store access_token in memory (not localStorage). Attach Authorization: Bearer &lt;token&gt; to API client. Expose user, permissions, isAuthenticated, login, logout. Optional: token refresh (POST /auth/refresh) before expiry.
>
> **4. API client**  
> Generate TypeScript client from backend OpenAPI (e.g. @hey-api/openapi-ts) into `frontend/src/client/`. Use for auth/login and users/me (and future endpoints). Script to regenerate client (e.g. scripts/generate-client.sh or .ps1).
>
> **5. Shell layout**  
> 240px navy sidebar, 56px white header with border (per design system). Scrollable content area. Shell wraps protected routes.
>
> **6. Dashboard**  
> After login, show current user name and list of effective permission keys. Data from GET /api/v1/users/me with Bearer token.
>
> ### User Stories
>
> - **As a user**, I open the app, see the login page, enter email and password, submit, and land on a dashboard that shows my name and permissions in the design-system shell.
>
> ### Success Criteria
>
> - [ ] Login page → email/password → POST /auth/login → token stored → redirect to dashboard.
> - [ ] Shell matches design system (navy sidebar, white header).
> - [ ] users/me called with Bearer; response drives dashboard.
> - [ ] API client generated from OpenAPI; type-safe.
> - [ ] No CRUD UI for tenants/users/roles in this spec.
>
> ### Out of Scope
>
> - Tenant/User/Group/Role CRUD UI (Phase 5b).
> - Okta or external IdP.
> - Other modules (work orders, assets).

---

## Steps 2–7 (summary)

- **Clarify:** Constitution + design system + Spec for layout or auth flow.
- **Plan:** Design system + Spec; order: routing and login form → auth store and API client → shell → dashboard.
- **Tasks:** Spec + Plan.
- **Implement:** Tasks + Spec; reference design system for shell and theme.

---

## Verification

- [ ] Login → POST /auth/login → token → redirect to dashboard with name and permissions.
- [ ] Shell matches design system.
- [ ] users/me with Bearer drives dashboard; API client used.
- [ ] No CRUD UI in this spec.
