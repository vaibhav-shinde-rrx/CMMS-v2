# CMMS Web Portal

Greenfield CMMS (Computerized Maintenance Management System) web portal. Phase 1 provides the foundational scaffold: backend health API, frontend shell, Docker Compose, and CI.

## Prerequisites

- **Docker Desktop** (Windows primary)
- Git

## Quick start

1. Clone the repository and `cd` into it.
2. Copy `.env.example` to `.env` (required; use placeholder values as needed).
3. Run:
   ```bash
   docker compose up --build
   ```
4. Backend: http://localhost:8000  
   Health: http://localhost:8000/health and http://localhost:8000/ready  
   API docs: http://localhost:8000/docs  
5. Frontend: http://localhost:5173 (or port shown in compose; see `compose.override.yml`).

## Scripts

From repository root (PowerShell or Bash):

| Script | Description |
|--------|-------------|
| `./scripts/lint.sh` or `scripts/lint.ps1` | Backend (Ruff) + frontend (ESLint) |
| `./scripts/test.sh` or `scripts/test.ps1` | Backend pytest |
| `./scripts/build-docs.sh` or `scripts/build-docs.ps1` | Build MkDocs to `docs/site/` |
| `./scripts/generate-client.sh` or `scripts/generate-client.ps1` | API client (placeholder until OpenAPI) |

## Backend (without Docker)

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

## Frontend (without Docker)

```bash
cd frontend
npm install
npm run dev
```

## Ports

- Backend: 8000  
- Frontend (dev): 5173; (container): 80  
- PostgreSQL: 5432  

See `.env.example` and `compose.yml` for overrides.

## Branch protection

CI must pass and at least one approval is required before merge to `main`. See `.github/workflows/` and repository settings.

## Documentation

- [Quickstart](specs/001-foundation-scaffold/quickstart.md)
- [ADR index](docs/adr/index.md)
- [Constitution](.specify/memory/constitution.md)
