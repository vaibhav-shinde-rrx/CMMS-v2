# Implementation Plan: Docker and Dependencies Alignment (subspec)

**Branch**: `003-docker-build-adminer` | **Date**: 2026-03-06 | **Spec**: [spec.md](spec.md)  
**Input**: Sub-spec from `specs/003-docker-build-adminer/subspecs/docker-deps-alignment/spec.md`

## Summary

Align the frontend Docker image Node version with dependency engine requirements (>=20.19) and switch the frontend Dockerfile to a 3-stage pattern (install → build → serve) so that `docker compose build` completes without npm EBADENGINE warnings. Pin Node to `node:20.19-alpine`; use `npm ci` in the install stage; document Node version and port layout in quickstart/README. No Compose restructuring; no backend changes.

## Technical Context

**Language/Version**: Node 20.19+ (frontend build image); no backend code changes  
**Primary Dependencies**: npm (lockfile-based install), Node 20.19-alpine base image, nginx (serve stage), existing frontend stack (Vite, React, etc.)  
**Storage**: N/A  
**Testing**: No new test modules; manual verification via `docker compose build` and `docker compose up --build`  
**Target Platform**: Docker (Linux containers); Docker Desktop on Windows / Linux CI  
**Project Type**: Infrastructure / build configuration (frontend Docker + docs)  
**Performance Goals**: Build completes without engine warnings; layer caching improved by 3-stage split  
**Constraints**: No Compose restructuring; no regressions to existing stack startup  
**Scale/Scope**: Single frontend Dockerfile; one lock file; documentation updates

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Relevance | Status |
|-----------|-----------|--------|
| **I–IV** | No API, services, or type changes | ✅ N/A |
| **V** Folder structure | No new folders; only `docker/frontend.Dockerfile` and docs | ✅ Preserved |
| **VI** No monoliths | No change to coupling | ✅ N/A |
| **VII** Docker & build reproducibility | Core of subspec: pinned Node, npm ci, 3-stage; no SSL bypass | ✅ Addressed |
| **VIII** Security | No secrets; no new exposure | ✅ N/A |
| **IX** Testing | No new tests required by spec | ✅ N/A |
| **X–XIII** | No data layer, no new APIs, no structural change | ✅ N/A |

**Gate result**: PASS.

## Project Structure

### Documentation (this subspec)

```text
specs/003-docker-build-adminer/subspecs/docker-deps-alignment/
├── plan.md              # This file
├── research.md          # Phase 0
├── data-model.md        # Phase 1 (minimal)
├── quickstart.md        # Phase 1 (build + verify steps)
├── contracts/           # Phase 1 (frontend Dockerfile contract)
│   └── frontend-dockerfile.md
└── tasks.md             # From /speckit.tasks (not created by plan)
```

### Source Code (repository root)

```text
docker/
└── frontend.Dockerfile  # 3-stage: install (node:20.19-alpine, npm ci) → build → serve (nginx)

frontend/
├── package.json
└── package-lock.json    # Regenerate with Node >=20.19 if needed; commit

compose.yml              # Unchanged (ports stay in main compose)
compose.override.yml     # Unchanged (optional override for ports)
```

**Structure Decision**: Only `docker/frontend.Dockerfile` and documentation (quickstart or parent README) are modified; no new directories.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| *(none)* | — | — |

## Phase 0 & Phase 1 Artifacts

- **research.md**: Decisions on Node 20.19 pin, 3-stage Dockerfile, Compose documentation-only, lock file alignment.
- **data-model.md**: No domain entities; build/infra only.
- **contracts/frontend-dockerfile.md**: Contract for the 3-stage frontend Dockerfile (stages, base image, install command).
- **quickstart.md**: Steps to build and verify the frontend image and stack; Node version and lock file regeneration note.

**Post–Phase 1 Constitution re-check**: PASS.
