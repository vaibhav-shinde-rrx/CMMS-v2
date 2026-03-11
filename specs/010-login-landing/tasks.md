# Tasks: CMMS Login / Landing Page Only

**Input**: Design documents from `specs/010-login-landing/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/auth-login-reference.md  
**Design source**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`). Login frame = UI source of truth; replicate layout and visuals as-is (allowed changes per spec).

**Organization**: Single user story (US1). Tasks ordered so design reference and foundation are in place before UI implementation.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[US1]**: User Story 1 — Sign In on Login Page (P1)
- All paths are under repository root; frontend work under `frontend/`

## Path Conventions

- **Frontend**: `frontend/src/` (pages, routes, contexts, assets), `frontend/tests/`
- **Assets**: `ref_docs/svg/` (source); `frontend/src/assets/` or `frontend/public/` (consumed by app)

---

## Phase 1: Setup (Design reference & assets)

**Purpose**: Ensure design source and branding assets are available so implementation can match Figma Make UI as-is.

- [x] T001 Ensure branding assets are available to the frontend: copy or link `ref_docs/svg/perceptiv.svg` and `ref_docs/svg/perceptiv-icon.svg` into `frontend/src/assets/` or `frontend/public/` so the login page can import or reference them per project convention.
- [x] T002 Obtain and document the Figma Make login frame reference for implementation: use Figma MCP `get_design_context` and `get_screenshot` for the login frame (fileKey `v8mznlVYCEG66BxD6UVqK2`; nodeId from file root `0:1` or login frame if known). Save or reference the screenshot and layout/typography/spacing notes so implementers can replicate the UI as-is in `frontend/src/pages/LoginPage.tsx`.

---

## Phase 2: Foundational (Auth & routing)

**Purpose**: Auth token storage and route behavior MUST be in place before the login page can satisfy redirect and session requirements.

**⚠️ CRITICAL**: User story implementation (Phase 3) depends on this phase.

- [x] T003 Extend AuthContext to store refresh_token when the API returns it: in `frontend/src/contexts/AuthContext.tsx`, after successful login store both `access_token` and `refresh_token` (when present) in sessionStorage (or existing storage pattern); keep using access_token for Bearer and API client. See `specs/010-login-landing/research.md` and `specs/006-own-auth-authorization/contracts/auth-api.md`.
- [x] T004 Ensure the app has a public route for `/login` and a redirect for authenticated users: in `frontend/src/router.tsx` or `frontend/src/routes/`, configure so that when the user is authenticated and visits `/login`, they are redirected to `/platform` without seeing the login form. Ensure `/platform` exists (placeholder OK) as redirect target.

---

## Phase 3: User Story 1 — Sign In on Login Page (Priority: P1) — MVP

**Goal**: User sees a login page that matches the Figma Make design (layout, spacing, typography, responsive behavior). User can sign in with email/password; on success tokens are stored and user is redirected to `/platform`. On failure a generic error is shown. No demo credentials box; "Contact your administrator" as plain text (no link). Loading state during request.

**Independent Test**: Open `/login`, confirm layout/visuals match design (no demo box; "Contact your administrator" only). Submit valid credentials → redirect to `/platform` and session stored. Submit invalid credentials → generic error. When already authenticated, visiting `/login` → redirect to `/platform`.

### Implementation for User Story 1

- [x] T005 [P] [US1] Using the Figma Make login frame design context and screenshot (fileKey `v8mznlVYCEG66BxD6UVqK2`), document in a short implementation note the exact layout structure (left panel vs right panel), spacing values, typography (font sizes, weights), colors, and responsive rule (left panel `hidden lg:flex`, form panel always visible; mobile logo in form area on small) so `frontend/src/pages/LoginPage.tsx` can be implemented to match the design as-is.
- [x] T006 [US1] Implement the login page shell in `frontend/src/pages/LoginPage.tsx`: two-panel layout (left marketing panel, right form panel); left panel visible on large viewports only (`hidden lg:flex`), right panel full-width on small and fixed width on large per design; use Tailwind and breakpoint `lg` to match Figma Make responsive behavior.
- [x] T007 [US1] In `frontend/src/pages/LoginPage.tsx` build the left (marketing) panel content from the design: logo (from project assets), headline/copy, and any stats or chart placeholders per Figma Make login frame; apply spacing, typography, and visual hierarchy from the design reference. Do not add a demo credentials box.
- [x] T008 [US1] In `frontend/src/pages/LoginPage.tsx` build the right (form) panel: email input, password input (with show/hide toggle if in design), Sign In button, and the line "Contact your administrator" as plain text only (no link). Omit the demo credentials box. Match spacing, typography, and visual hierarchy from the Figma Make login frame; use logo in the form area on small viewports if the design shows it.
- [x] T009 [US1] In `frontend/src/pages/LoginPage.tsx` wire the form to auth: on submit call AuthContext `login(email, password)` (which uses `frontend/src/client/auth.ts` to POST /api/v1/auth/login). On success (tokens stored by context), redirect to `/platform` via TanStack Router (e.g. `useNavigate` or router API). On failure set a generic error message (e.g. "Invalid email or password." or "Something went wrong. Please try again.") and do not reveal which field was wrong.
- [x] T010 [US1] In `frontend/src/pages/LoginPage.tsx` add loading state: while the login request is in progress disable the submit button and show a spinner (or equivalent) so the user cannot double-submit; clear loading state on success or error. Handle network/API failure with the same generic error message.
- [x] T011 [US1] In `frontend/src/pages/LoginPage.tsx` use the project logo assets (e.g. `frontend/src/assets/perceptiv.svg`, `perceptiv-icon.svg`) for branding in both panels per the design hierarchy; ensure they match the visual placement and size from the Figma Make login frame.
- [x] T012 [US1] Add client-side validation in `frontend/src/pages/LoginPage.tsx`: require non-empty email and password before submit; optional email format check; show appropriate inline or summary message for invalid input per spec edge case (empty or invalid format).

**Checkpoint**: User Story 1 is complete. Login page matches design, submits to POST /api/v1/auth/login, stores tokens, redirects to `/platform`, shows loading and generic error, and authenticated users are redirected from `/login` to `/platform`.

---

## Phase 4: Polish & Cross-Cutting

**Purpose**: Optional E2E and final validation.

- [ ] T013 [P] Optional: Add a Playwright E2E test in `frontend/tests/` that loads `/login`, submits valid credentials, asserts redirect to `/platform`; and submits invalid credentials and asserts a generic error message is shown and user remains on login. Run against the running backend per constitution (see `specs/010-login-landing/quickstart.md`).
- [ ] T014 Run quickstart validation: start backend and frontend per `specs/010-login-landing/quickstart.md`, open `/login`, verify layout matches Figma Make design (spacing, typography, responsive behavior, no demo box, "Contact your administrator" only), complete login flow (valid/invalid), and confirm authenticated redirect from `/login` to `/platform`.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately. T001 and T002 can be done in parallel.
- **Phase 2 (Foundational)**: Depends on Phase 1 (assets and design ref available). T003 and T004 can be done in parallel after Phase 1.
- **Phase 3 (US1)**: Depends on Phase 2. T005 can run first; T006–T012 should run in order (shell → content → wiring → loading → branding → validation) or in small parallel groups where no file conflict.
- **Phase 4 (Polish)**: Depends on Phase 3. T013 is optional; T014 runs last.

### User Story Dependencies

- **User Story 1 (P1)** is the only story. It depends on Phase 1 and Phase 2. No other user stories in this feature.

### Within User Story 1

- T005 (design note) should complete first so T006–T012 have a clear reference.
- T006 (shell) before T007–T008 (panel content and form).
- T009 (auth wiring) and T010 (loading) can be done with T008 (form UI).
- T011 (logos) and T012 (validation) can be done in parallel with each other after form and wiring are in place.

### Parallel Opportunities

- **Phase 1**: T001 and T002 can run in parallel.
- **Phase 2**: T003 and T004 can run in parallel.
- **Phase 3**: T005 is standalone; T011 and T012 can run in parallel after T008–T010.
- **Phase 4**: T013 (if implemented) can run in parallel with any final manual checks before T014.

---

## Parallel Example: User Story 1

```text
# After T006 (shell) is done, content and wiring can be split:
T007: Left panel content in frontend/src/pages/LoginPage.tsx
T008: Right panel form + submit handler in frontend/src/pages/LoginPage.tsx

# After T008–T010 are done:
T011: Logo usage in frontend/src/pages/LoginPage.tsx
T012: Validation in frontend/src/pages/LoginPage.tsx
```

---

## Implementation Strategy

### MVP First (User Story 1 only)

1. Complete Phase 1: Setup (assets + design reference).
2. Complete Phase 2: Foundational (AuthContext refresh_token storage + route/redirect).
3. Complete Phase 3: User Story 1 (LoginPage UI as-is from Figma Make + form wiring + loading + error + redirect).
4. **STOP and VALIDATE**: Manually test login page design and flow per Independent Test.
5. Optionally run Phase 4 (E2E, quickstart validation).

### Design-fidelity order

1. Get Figma Make login frame screenshot and context (T002, T005).
2. Build layout and panels to match (T006, T007, T008).
3. Wire auth, loading, and error (T009, T010).
4. Apply branding and validation (T011, T012).

---

## Notes

- [P] = safe to run in parallel (different subtasks or no shared file dependency).
- [US1] = task belongs to User Story 1 (Sign In on Login Page).
- Every task includes a concrete file path or artifact.
- 007 API contracts and contract-updates.md are for project context; this feature only uses 006 auth login. FRD is for §5.0 (auth) and design/UX context.
- To match the UI “as-is” from Figma Make, use the screenshot and design context from the login frame throughout implementation (T005–T012).
