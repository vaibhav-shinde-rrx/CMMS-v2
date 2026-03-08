# Contract: Security Module Input (72-Byte Limit) — Subspec

**Subspec**: passlib-bcrypt-compat  
**Date**: 2026-03-08

## Purpose

Document the input constraint for the central password-hashing function so that the underlying bcrypt library never receives a password longer than 72 bytes (its effective maximum). This avoids opaque `ValueError: password cannot be longer than 72 bytes` in production or seed.

## Scope

- **backend/app/core/security.py** — Module that provides `hash_password(plain_password: str) -> str` and `verify_password(plain_password: str, hashed: str | None) -> bool`.
- Callers: seed (init_db), user creation, password change (auth service).

## Contract

1. **Input to hash_password**  
   The plaintext password passed to `hash_password` MUST have an effective length of at most 72 bytes when encoded as UTF-8. The implementation MAY:
   - Enforce this inside `hash_password` (e.g. raise a clear `ValueError` or truncate to 72 bytes UTF-8 and document truncation), or
   - Rely on callers and schema validation (e.g. max length on password fields) so that no caller ever passes a longer string.

2. **Verification**  
   `verify_password` receives the same plaintext and the stored hash; the same 72-byte limit applies to the plaintext. No change to the signature or return type.

3. **Error behavior**  
   If the implementation chooses to enforce the limit inside the security module and the input exceeds it, the module MUST raise a clear error (e.g. "Password must be at most 72 bytes") and MUST NOT let the underlying library raise an opaque 72-byte error.

## Out of Scope

- Changing the hashing algorithm or the stored hash format.
- Adding new parameters or optional flags to the security module beyond what is needed to enforce this contract.
