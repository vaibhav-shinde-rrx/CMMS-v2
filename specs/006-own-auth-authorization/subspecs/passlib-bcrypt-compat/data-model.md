# Data Model: Passlib and Bcrypt Compatibility (Subspec)

**Subspec**: passlib-bcrypt-compat  
**Parent**: [006-own-auth-authorization](../../spec.md)  
**Date**: 2026-03-08

## Scope

This subspec **does not introduce or change any database entities, tables, or migrations**. It fixes dependency compatibility and optionally tightens input handling in the central security module. The following describes how the fix relates to existing data.

## Existing Entities (Unchanged)

- **users** — Already stores `password_hash` (and optional `password_salt`). Seed creates or updates the System Admin user with a bcrypt hash. This subspec does not change the column type, length, or semantics; it only ensures that the hash is produced successfully at startup (seed) and that verification continues to work.
- **Central security module** — Provides `hash_password(plaintext)` and `verify_password(plaintext, stored_hash)`. No new functions or parameters; at most, input validation or truncation to enforce the 72-byte effective limit so the underlying library never receives an over-length value.

## State and Invariants

- **Seed idempotency**: Unchanged. Seed still creates the System Admin user if missing and may set or update `password_hash` if null; it does not re-hash on every startup if the user already has a hash.
- **Stored hash format**: Unchanged (bcrypt). Pinning bcrypt to 4.0.1 does not alter the format; existing hashes remain valid.

## Validation Rules (from spec)

- Passwords supplied to the hashing function must be constrained or handled so that the effective input to bcrypt does not exceed 72 bytes (FR-005). This can be enforced in the security module (e.g. reject with a clear error or truncate to 72 bytes UTF-8) or by policy (e.g. max length in Pydantic schemas); the implementation plan leaves the exact location to tasks.
