# Research: Docker and Dependencies Alignment (subspec)

**Feature**: Docker and Dependencies Alignment (Node engine + build reproducibility)  
**Date**: 2026-03-06  
**Parent**: 003-docker-build-adminer

## 1. Node version pin for frontend image

**Decision**: Use the minimum Node version that satisfies current dependency engine requirements. Current strictest requirement is >=20.19 (from @tanstack/react-router, @tanstack/history, eslint-visitor-keys). Pin to `node:20.19-alpine` (or the latest 20.19.x-alpine tag available) so that `npm ci` runs without EBADENGINE warnings.

**Rationale**: Clarification chose "pin to minimum that satisfies current deps". This minimizes change from the current 20.18 pin, satisfies FR-001 and FR-002, and leaves a single place to bump (e.g. to 22-alpine) when dependencies require it.

**Alternatives considered**:
- Node 22 LTS: More headroom but a larger jump; not required by current deps.
- Pinning by digest: Acceptable for maximum reproducibility; spec allows it; can be added in implementation if desired.

## 2. Frontend Dockerfile 3-stage layout

**Decision**: Use a 3-stage Dockerfile: (1) **install** — base `node:20.19-alpine`, copy only package.json + package-lock.json, run `npm ci`; (2) **build** — FROM install, copy frontend source, run `npm run build`; (3) **serve** — FROM nginx:alpine, copy dist from build stage, expose 80, CMD nginx.

**Rationale**: Clarification chose 3-stage. Separating install from build improves layer caching (deps layer invalidated only when lock file or manifest change). Aligns with spec FR-002, FR-003 and Key Entities.

**Alternatives considered**:
- Keeping 2-stage (builder + serve): Simpler but less cache-efficient; spec and clarification require 3-stage.

## 3. Compose and documentation

**Decision**: Do not restructure Compose. Keep current port definitions in main compose.yml. Document in quickstart (or parent quickstart / README) which Node version is used for the frontend build, how to regenerate the lock file with that version, and how port mappings work (including that compose.override.yml can override ports e.g. for Windows). No new compose.override requirement; existing override pattern remains valid.

**Rationale**: Clarification chose "document current layout only; no compose restructuring". Satisfies FR-004 and SC-003 without touching compose structure.

**Alternatives considered**:
- Moving ports to override only: Rejected per clarification.

## 4. Lock file alignment

**Decision**: The lock file (package-lock.json) must be generated with Node >=20.19 (same as the image). Document in quickstart/README that developers should run `npm install` (or ensure lock file is up to date) using Node 20.19 or higher locally before committing, so that Docker build and local are aligned. If the lock file was generated with 20.18, re-run `npm install` with Node 20.19+ and commit the updated lock file as part of this subspec.

**Rationale**: FR-003 requires lock file generated with a Node version satisfying the same engine requirements as the image. Prevents EBADENGINE when the image is updated to 20.19.

**Alternatives considered**:
- Leaving lock file as-is: Risk of drift; if lock file was generated with 20.18, npm ci in 20.19 image may still work but some tools may warn; regenerating with 20.19+ is the clean approach.
