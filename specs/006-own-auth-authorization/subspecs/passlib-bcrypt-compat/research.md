# Research: Passlib and Bcrypt Compatibility for Docker Startup

**Subspec**: passlib-bcrypt-compat | **Date**: 2026-03-08

## Problem Summary

- On `docker compose up --build`, application startup fails during seed when hashing the System Admin password.
- Observed errors:
  1. **Version detection**: `AttributeError: module 'bcrypt' has no attribute '__about__'` — passlib’s bcrypt handler reads `bcrypt.__about__.__version__`; newer bcrypt (4.1+) removed `__about__`.
  2. **72-byte limit**: `ValueError: password cannot be longer than 72 bytes` — raised during passlib’s internal `detect_wrap_bug()` (it hashes a long test string); the underlying bcrypt C library enforces a 72-byte limit. User passwords (e.g. "SystemPass1!") are short; the failure is triggered by passlib’s internal use of a long string, not by the seed password itself when a compatible bcrypt version is used.

## Decision 1: Pin bcrypt to 4.0.1

**Decision**: Pin `bcrypt==4.0.1` in the backend so that passlib’s version check and internal checks succeed.

**Rationale**: 
- bcrypt 4.0.1 still exposes version info that passlib expects and does not trigger the 72-byte error in passlib’s internal test when used with passlib 1.7.4.
- Newer bcrypt (e.g. 4.1+) changed/removed `__about__`, causing passlib’s optional version read to fail; that failure is then followed by the internal `detect_wrap_bug` path which can surface the 72-byte limit on the test vector.
- Pinning to 4.0.1 is a well-documented workaround for “passlib + Python 3.12 + Docker” until passlib or bcrypt improve compatibility.

**Alternatives considered**:
- **Upgrade passlib**: passlib is not actively maintained; no release fixes the bcrypt 4.1+ / `__about__` issue.
- **Use bcrypt directly**: Would require replacing passlib with direct bcrypt calls everywhere (security module, tests). Larger change and not required if pinning resolves the issue.
- **Switch to argon2**: Different algorithm; would require migration of existing hashes and policy change; out of scope for this subspec.

## Decision 2: Pin passlib[bcrypt] to 1.7.4

**Decision**: Pin `passlib[bcrypt]==1.7.4` (already in use); keep it explicit so the stack is reproducible.

**Rationale**: 
- Constitution VIII specifies “bcrypt via passlib or equivalent”; keeping passlib preserves that.
- 1.7.4 is the last stable release and works with bcrypt 4.0.1 in Python 3.12 for our use case (hash/verify, seed, login, change-password).

**Alternatives considered**: None; version already in use; explicit pin avoids transitive upgrades.

## Decision 3: Input handling (72-byte limit)

**Decision**: Ensure all callers supply plaintext passwords that are at most 72 bytes (UTF-8) before calling the central hash function. Optionally enforce this inside the security module (e.g. truncate or reject with a clear error) so that no code path can trigger the library’s 72-byte error.

**Rationale**: 
- Bcrypt’s 72-byte limit is a standard constraint; our policy (e.g. FRD complexity) already keeps passwords short. Explicit handling prevents future regressions if a long string is ever passed (e.g. misconfiguration or test).
- Prefer validation or documented truncation in one place (security module) rather than relying on every caller.

**Alternatives considered**:
- **Do nothing**: Relies on “we never pass long passwords.” Acceptable if we pin bcrypt 4.0.1 and no internal passlib path hits the limit; adding a single check or truncation is low cost and documents the contract.
- **Pre-hash with SHA-256**: Some systems hash the password with SHA-256 then feed the hex digest to bcrypt to avoid the 72-byte limit. Adds complexity and diverges from “bcrypt only”; not chosen for this subspec.

## Decision 4: Backward compatibility

**Decision**: Do not change the hash format or algorithm. Existing stored hashes (bcrypt) must continue to verify. Pinning bcrypt to 4.0.1 does not change the format; verification of existing hashes remains valid.

**Rationale**: FR-005 and SC-004 require no regressions; existing users and the seed user must still be able to log in after the fix.

## Summary Table

| Topic              | Decision              | Rationale |
|--------------------|-----------------------|-----------|
| bcrypt version     | Pin bcrypt==4.0.1     | Compatible with passlib 1.7.4; avoids __about__ and internal 72-byte failure path. |
| passlib version    | Pin passlib[bcrypt]==1.7.4 | Keeps constitution-aligned stack; reproducible. |
| 72-byte handling   | Enforce ≤72 bytes in security module or callers | Prevents opaque library errors; documents contract. |
| Backward compat    | No algorithm change   | Existing hashes keep working. |
