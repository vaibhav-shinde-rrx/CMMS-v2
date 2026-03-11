# Data Model: 010-login-landing

**Feature**: CMMS Login / Landing Page Only  
**Branch**: `010-login-landing`

This feature does not introduce any server-side entities or database changes. The following describes **client-side state** only.

---

## Client-side state

### 1. Login form state (ephemeral, component state)

| Field / state   | Type    | Description |
|-----------------|---------|-------------|
| email           | string  | User-entered email; cleared or retained per UX (spec does not mandate clear on error). |
| password        | string  | User-entered password; never persisted; clear on submit or on error per implementation. |
| loading         | boolean | True from form submit until API success or error; drives disabled button and spinner. |
| error           | string  | Generic error message to show (e.g. "Invalid email or password."); null when no error. |
| showPassword    | boolean | Optional; toggles password visibility (eye icon) per design. |

Validation: non-empty email and password before submit; email format validation optional but recommended. Invalid input can show inline or summary message per spec edge case.

---

### 2. Session / tokens (AuthContext; persisted for session)

| Artifact        | Storage        | Description |
|-----------------|----------------|-------------|
| access_token    | sessionStorage | JWT or opaque token from POST /api/v1/auth/login; used as Bearer for API calls. |
| refresh_token   | sessionStorage | Optional; stored when API returns it; used for future refresh flow (not in scope for 010). |

Existing AuthContext uses a single key (e.g. `cmms_access_token`) for the access token. Per spec, also store refresh_token when returned; storage format (second key vs. JSON object) is an implementation detail consistent with existing auth context.

---

### 3. Current user (AuthContext; in-memory after fetch)

After successful login, AuthContext fetches GET /api/v1/users/me and holds:

- user (e.g. id, email, name, tenant, permissions)
- permissions (string[])
- roleLabel (derived)
- isAuthenticated: true

Used for route guard (redirect authenticated user from /login to /platform) and for future screens; not displayed on the login page itself.

---

## No server-side entities

- No new backend tables or API endpoints.
- Auth and user data are defined in 006/007; this feature only consumes POST /api/v1/auth/login and, after login, GET /api/v1/users/me via existing client and context.
