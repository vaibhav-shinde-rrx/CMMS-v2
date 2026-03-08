# Tasks: Own Authentication and Authorization for CMMS User Management

**Input**: Design documents from `specs/006-own-auth-authorization/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/auth-api.md, quickstart.md

**Tests**: Constitution Principle IX requires new features to add or update tests. Backend tests are included; test directory mirrors `backend/app/` per plan.

**Organization**: Tasks grouped by user story (US1–US5). User Story 6 (lockout) is implemented within US1 (login flow).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story (US1–US5). Setup and Foundational phases have no story label.
- Include exact file paths in descriptions.

## Path Conventions

- Backend: `backend/app/`, `backend/tests/` (mirror `backend/app/` structure per constitution).

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Dependencies and enum extension required for auth.

- [x] T001 Add PyJWT and passlib[bcrypt] to backend/pyproject.toml (run `uv add pyjwt "passlib[bcrypt]"` in backend/)
- [x] T002 [P] Add USER_LOGIN_FAILED to ActionType in backend/app/models/enums.py; re-export in backend/app/models/__init__.py if needed

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core auth infrastructure that MUST be complete before any user story. No user story work can begin until this phase is complete.

- [x] T003 Extend backend/app/core/config.py with JWT_SECRET_KEY (required), JWT_ALGORITHM (default HS256), JWT_ACCESS_EXPIRES_SECONDS, JWT_REFRESH_EXPIRES_DAYS, JWT_ISSUER, JWT_AUDIENCE (optional), LOCKOUT_FAILED_ATTEMPTS, LOCKOUT_DURATION_MINUTES (Pydantic Settings, validation at startup)
- [x] T004 Implement backend/app/core/security.py: password hash and verify (bcrypt via passlib), JWT encode (create access token with claims sub/email/tenant_id/is_system_user/permissions/exp/iat/iss/aud) and decode (validate signature and exp), SHA-256 refresh token hash utility; never log or return password/hash
- [x] T005 [P] Implement backend/app/schemas/auth.py: LoginRequest (email, password), RefreshRequest (refresh_token), LogoutRequest (refresh_token), ChangePasswordRequest (currentPassword, newPassword), TokenResponse (access_token, token_type, expires_in, optional refresh_token), CurrentUserResponse (user_id, email, first_name, last_name, tenant_id, is_system_user, permissions), ErrorResponse (errorCode, message)
- [x] T006 Implement backend/app/db/repositories/refresh_token.py: create(token_hash, user_id, expires_at), get_by_token_hash(token_hash), revoke(refresh_token_id or row), revoke_all_for_user(user_id); accept AsyncSession in constructor
- [x] T007 Implement effective permission resolution: given user_id (and optional tenant_id for primary), return set of permission keys by walking User → TENANT_USERS → USER_GROUP_USERS → GROUP_ROLES → ROLES → ROLE_MODULE_PERMISSIONS → MODULE_PERMISSIONS (permission_key); implement in backend/app/services/auth_service.py as resolve_effective_permissions or in backend/app/core/permissions.py; use existing repositories in backend/app/db/repositories/ (tenant_user, user_group_user, group_role, role_module_permission, module_permission)
- [x] T008 Implement audit write for auth events: write entry to AUDIT_LOG with action_type (USER_LOGIN, USER_LOGIN_FAILED, USER_LOGOUT, USER_PASSWORD_CHANGE), entity_name USER, entity_id, changed_by, tenant_id; OldValue/NewValue must NEVER contain password or hash; implement in backend/app/services/audit_service.py (new) or as helper in backend/app/services/auth_service.py

**Checkpoint**: Foundation ready — user story implementation can begin.

---

## Phase 3: User Story 1 - Sign in with email and password (Priority: P1) — MVP

**Goal**: User can sign in with email and password; receive access token (and optional refresh token); lockout and audit (USER_LOGIN, USER_LOGIN_FAILED) without credential leakage.

**Independent Test**: POST /api/v1/auth/login with valid credentials returns 200 and tokens; invalid/locked/inactive returns 401 with generic message; audit entries written; no password in logs or audit.

### Implementation for User Story 1

- [x] T009 [US1] Implement AuthService.login in backend/app/services/auth_service.py: get user by email (UserRepository), verify password (security), reject if not is_active or locked (lockout_until in future); resolve primary tenant (first active tenant_users + tenant), reject 403 if no active tenant; on failure increment failed_login_attempts, if >= N set is_locked and lockout_until, write USER_LOGIN_FAILED audit (no credentials), return generic error; on success update last_login_at, reset failed_login_attempts and clear is_locked/lockout_until, write USER_LOGIN audit, build JWT (claims: sub, email, tenant_id, is_system_user, permissions from resolve_effective_permissions), create refresh token row (SHA-256 hash), return TokenResponse
- [x] T010 [US1] Implement POST /api/v1/auth/login in backend/app/api/v1/auth.py: body LoginRequest, call AuthService.login, return 200 TokenResponse or 401/403 with structured body (errorCode AUTH_INVALID_CREDENTIALS or equivalent, message generic); no password in response or logs
- [x] T011 [US1] Add backend/tests/api/v1/test_auth.py: test login success (200, tokens, last_login_at updated, USER_LOGIN audit); test invalid credentials (401, generic message, USER_LOGIN_FAILED audit, no credentials in audit); test locked account (401 generic); test inactive tenant (403); use isolated test DB fixtures per constitution

**Checkpoint**: Login and lockout work; audit written; tests pass.

---

## Phase 4: User Story 2 - Access protected resources with token (Priority: P1)

**Goal**: Bearer token validated; CurrentUser built from JWT claims; 401 on missing/invalid/expired token.

**Independent Test**: Request with valid Bearer token to a protected route succeeds; request without token or with invalid/expired token returns 401 with structured response.

### Implementation for User Story 2

- [x] T012 [US2] Implement get_current_user dependency in backend/app/core/dependencies.py: extract Authorization Bearer token from request, validate JWT via security.decode (signature, exp, iss/aud if configured), build CurrentUser (user_id, email, tenant_id, is_system_user, permissions from claims), raise HTTPException 401 with ErrorResponse (errorCode AUTH_TOKEN_INVALID) if missing/invalid/expired; dependency injectable for all protected routes
- [x] T013 [US2] Add backend/tests/api/v1/test_auth.py or test_dependencies.py: protected route with valid token returns 200 and current user context; missing token 401; invalid/expired token 401; response body has errorCode and message

**Checkpoint**: get_current_user works; protected routes can depend on it.

---

## Phase 5: User Story 3 - Permission checks and current user profile (Priority: P1)

**Goal**: require_permission(permission_key) dependency; GET /api/v1/users/me returns current user and permission keys.

**Independent Test**: GET /api/v1/users/me with valid token returns 200 and user + permissions; endpoint protected by require_permission returns 403 when permission not in token.

### Implementation for User Story 3

- [x] T014 [US3] Implement require_permission(permission_key) in backend/app/core/dependencies.py: Depends(get_current_user), return 403 with structured body (errorCode AUTH_FORBIDDEN) if permission_key not in current_user.permissions
- [x] T015 [US3] Implement GET /api/v1/users/me in backend/app/api/v1/users.py: Depends(get_current_user), load user profile from UserRepository by current_user.user_id (or from token claims if sufficient), return CurrentUserResponse (user_id, email, first_name, last_name, tenant_id, is_system_user, permissions)
- [x] T016 [US3] Add backend/tests/api/v1/test_users_me.py: GET /users/me with valid token returns 200 and shape (user_id, email, permissions, etc.); without token 401; test require_permission 403 when permission missing (if applied to a test route)

**Checkpoint**: GET /users/me and require_permission work; frontend can consume current user and permissions.

---

## Phase 6: User Story 4 - Refresh token and logout (Priority: P2)

**Goal**: POST /auth/refresh rotates token (new access + refresh); POST /auth/logout revokes refresh token; USER_LOGOUT audit.

**Independent Test**: Refresh with valid token returns new tokens; reusing same refresh token returns 401; logout returns 204 and revokes token; refresh after logout returns 401.

### Implementation for User Story 4

- [x] T017 [US4] Implement AuthService.refresh and AuthService.logout in backend/app/services/auth_service.py: refresh — lookup by SHA-256(token), reject if not found/expired/revoked; revoke old row (IsRevoked=True, RevokedAt=now), create new refresh token row and new access token; return TokenResponse; logout — lookup by token_hash, set IsRevoked=True and RevokedAt=now, write USER_LOGOUT audit (entity USER, entity_id=user_id)
- [x] T018 [US4] Implement POST /api/v1/auth/refresh and POST /api/v1/auth/logout in backend/app/api/v1/auth.py: refresh body RefreshRequest, return 200 TokenResponse or 401 (AUTH_REFRESH_INVALID); logout body LogoutRequest, return 204 No Content
- [x] T019 [US4] Add backend/tests/api/v1/test_auth.py: refresh success returns new access_token and refresh_token; refresh with same token again 401; logout 204; refresh with logged-out token 401; USER_LOGOUT audit written on logout

**Checkpoint**: Refresh and logout work; rotation and audit verified.

---

## Phase 7: User Story 5 - Change password (Priority: P2)

**Goal**: POST /auth/change-password validates current password and complexity; updates hash and password_updated_at; revokes all refresh tokens for user; USER_PASSWORD_CHANGE audit without password in OldValue/NewValue.

**Independent Test**: Change password with correct current and valid new succeeds; wrong current 401; weak new 400; all refresh tokens for user revoked; audit has no password/hash.

### Implementation for User Story 5

- [x] T020 [US5] Implement AuthService.change_password in backend/app/services/auth_service.py: verify current password (security.verify), validate new password complexity (min 8 chars, 1 upper, 1 lower, 1 digit, 1 special per FRD §5.0.5); update user.password_hash and user.password_updated_at; call refresh_token repo revoke_all_for_user(user_id); write USER_PASSWORD_CHANGE audit (OldValue/NewValue must NOT contain password or hash)
- [x] T021 [US5] Implement POST /api/v1/auth/change-password in backend/app/api/v1/auth.py: Depends(get_current_user), body ChangePasswordRequest, call AuthService.change_password, return 200 or 204 on success; 401 wrong current password; 400 new password complexity validation error (structured ErrorResponse)
- [x] T022 [US5] Add backend/tests/api/v1/test_auth.py: change_password success (hash updated, refresh tokens revoked, USER_PASSWORD_CHANGE audit without password); wrong current 401; new password fails complexity 400; verify refresh tokens for user invalid after change

**Checkpoint**: Change password and refresh invalidation work; audit compliant.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Wire routers, standardize error responses, validate quickstart.

- [x] T023 Wire auth and users routers in backend/app/api/v1/__init__.py: include auth router with prefix /auth (routes login, refresh, logout, change-password), include users router with prefix /users (route GET /me); ensure api_v1_router exposes both
- [x] T024 Ensure all auth-related 401/403 responses use structured ErrorResponse (errorCode, message) in backend/app/api/v1/auth.py and backend/app/api/v1/users.py; no secrets in response or logs
- [x] T025 Run quickstart.md validation: set JWT_SECRET_KEY and DATABASE_URL in .env, start backend, run curl for login, GET /users/me, refresh, logout, change-password; document required env vars in .env.example (JWT_SECRET_KEY, optional JWT_ACCESS_EXPIRES_SECONDS, LOCKOUT_*); verify or add seed user with LOCAL auth and bcrypt password in backend/app/db/init_db.py for manual testing
- [x] T025a [P] Add backend/tests/services/test_auth_service.py: unit tests for AuthService (login success/failure/lockout, refresh rotation, logout, change_password) with mocked repositories and session; use pytest-asyncio and isolated fixtures
---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 — BLOCKS all user stories.
- **Phase 3 (US1)**: Depends on Phase 2 — MVP (login + lockout + audit).
- **Phase 4 (US2)**: Depends on Phase 2; can start after T004 (security) — get_current_user.
- **Phase 5 (US3)**: Depends on Phase 4 (get_current_user) — require_permission and GET /me.
- **Phase 6 (US4)**: Depends on Phase 2 and Phase 3 (login produces refresh token) — refresh and logout.
- **Phase 7 (US5)**: Depends on Phase 2 and Phase 4 (get_current_user) — change-password.
- **Phase 8 (Polish)**: Depends on Phases 3–7.

### User Story Dependencies

- **US1**: After Foundational only — no other story required.
- **US2**: After Foundational; required for US3 (get_current_user).
- **US3**: After US2 (needs get_current_user).
- **US4**: After US1 (refresh token created at login).
- **US5**: After US2 (change-password requires auth).

### Within Each User Story

- Implementation tasks before tests where tests depend on implementation; or write test contract first then implement (per team preference). Here: implement then add tests.
- Services before API routes (T009 before T010; T017 before T018; T020 before T021).

### Parallel Opportunities

- T002 [P] can run with T001.
- T005 [P] can run with T003, T004, T006 (different files).
- After Phase 2: US4 (refresh/logout) and US5 (change-password) can be developed in parallel with US2/US3 if different owners; US3 must wait for US2.

---

## Parallel Example: Phase 2

```text
# After T001, T002:
T003 (config) — then T004 (security uses config)
T005 [P] schemas — parallel with T006 (refresh_token repo), T007 (permission resolution), T008 (audit)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup).
2. Complete Phase 2 (Foundational).
3. Complete Phase 3 (US1: login, lockout, audit).
4. **STOP and VALIDATE**: Test login, lockout, audit via tests and quickstart.
5. Deploy/demo login flow.

### Incremental Delivery

1. Setup + Foundational → foundation ready.
2. US1 (login + lockout) → test independently → MVP.
3. US2 (get_current_user) → US3 (require_permission, GET /me) → test → full P1.
4. US4 (refresh, logout) → test.
5. US5 (change-password) → test.
6. Polish → quickstart and .env.example.

### Suggested MVP Scope

- **MVP**: Phase 1 + Phase 2 + Phase 3 (T001–T011). Delivers: POST /api/v1/auth/login with tokens, lockout, and audit; no refresh, logout, change-password, or GET /me yet.

---

## Notes

- [P] = different files, no dependency on incomplete tasks in same phase.
- [USn] maps task to user story for traceability.
- Each user story is independently testable per spec.
- Commit after each task or logical group.
- Backend tests mirror `backend/app/` under `backend/tests/`; use pytest-asyncio and isolated DB fixtures.
- No registration or global/per-IP rate limiting in scope.
