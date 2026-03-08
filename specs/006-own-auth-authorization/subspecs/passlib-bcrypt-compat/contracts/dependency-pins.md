# Contract: Dependency Pins for Password Hashing (Subspec)

**Subspec**: passlib-bcrypt-compat  
**Date**: 2026-03-08

## Purpose

Define the pinned dependency versions required so that application startup (including seed) and all password hash/verify code paths work in Python 3.12 and in Docker. This contract is for implementers and CI; it does not define an HTTP or CLI API.

## Required Pins

| Package           | Version   | Rationale |
|-------------------|-----------|------------|
| passlib[bcrypt]   | ==1.7.4   | Last stable; works with bcrypt 4.0.1; constitution specifies bcrypt via passlib. |
| bcrypt            | ==4.0.1   | Compatible with passlib 1.7.4; avoids `__about__` and internal 72-byte failure in passlib’s detect_wrap_bug path. |

## Where to Apply

- **backend/pyproject.toml** — In `[project]` `dependencies`, set the above versions (exact `==`).
- **backend/uv.lock** — Regenerate with `uv lock` after changing pyproject.toml; commit the updated lock file so Docker and CI use the same versions.

## Verification

- After pinning, `docker compose up --build` must complete without application startup errors.
- Seed must create or update the System Admin user with a stored password hash.
- Login with the seeded credentials must succeed (200 and tokens).
- Existing tests that exercise hash/verify or seed must pass.
