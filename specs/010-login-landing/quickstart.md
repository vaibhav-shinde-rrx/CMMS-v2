# Quickstart: 010-login-landing

**Feature**: CMMS Login / Landing Page Only  
**Branch**: `010-login-landing`

## Run the app

1. **Backend** (required for login API):
   ```bash
   cd backend && uv sync && uv run fastapi dev
   ```
   Or with Docker: `docker compose up -d backend` (if stack is configured).

2. **Frontend**:
   ```bash
   cd frontend && npm install && npm run dev
   ```
   Default: http://localhost:5173 (or per Vite config).

3. **Open**: http://localhost:5173/login (or the root if it redirects to /login when unauthenticated).

## Verify the login page

- **Design**: Compare the page to the Figma Make login frame ([User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface)). Layout, spacing, typography, and responsive behavior (left panel visible on large, hidden on small) should match; no demo credentials box; "Contact your administrator" as plain text (no link).
- **Flow**: Enter valid email/password → submit → loading state → redirect to `/platform`. Enter invalid credentials → generic error message.
- **Guard**: If already authenticated, visiting `/login` should redirect to `/platform`.
- **Branding**: Logo from project assets (e.g. `ref_docs/svg/perceptiv.svg` or `frontend/src/assets/perceptiv.svg`).

## Key references

| Artifact | Path |
|----------|------|
| Spec | [spec.md](./spec.md) |
| Plan | [plan.md](./plan.md) |
| Auth API contract | [specs/006-own-auth-authorization/contracts/auth-api.md](../006-own-auth-authorization/contracts/auth-api.md) |
| Auth login reference | [contracts/auth-login-reference.md](./contracts/auth-login-reference.md) |
| Figma Make design | https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface |
| Design system | `.specify/memory/design-system.md` |

## E2E (optional)

If Playwright is configured and backend is up:

```bash
cd frontend && npx playwright test
```

Add or run a test that: loads /login, submits valid credentials, asserts redirect to /platform; submits invalid credentials, asserts error message and no redirect.
