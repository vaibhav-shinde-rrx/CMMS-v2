"""Unit tests for password hashing and verification (security module)."""

import pytest

from app.core.security import hash_password, verify_password


def test_hash_password_returns_non_empty_different_from_plaintext() -> None:
    plain = "MySecret1!"
    hashed = hash_password(plain)
    assert hashed
    assert hashed != plain
    assert len(hashed) > len(plain)


def test_verify_password_matching_returns_true() -> None:
    plain = "MySecret1!"
    hashed = hash_password(plain)
    assert verify_password(plain, hashed) is True


def test_verify_password_wrong_plain_returns_false() -> None:
    plain = "MySecret1!"
    hashed = hash_password(plain)
    assert verify_password("WrongPass1!", hashed) is False


def test_verify_password_none_hash_returns_false() -> None:
    assert verify_password("any", None) is False


def test_hash_password_seed_string_succeeds() -> None:
    """Seed uses this password; must hash without error (passlib/bcrypt compatibility)."""
    seed_password = "SystemPass1!"
    hashed = hash_password(seed_password)
    assert hashed
    assert verify_password(seed_password, hashed) is True


def test_hash_password_over_72_bytes_raises_value_error() -> None:
    """Plaintext over 72 bytes UTF-8 must raise clear ValueError (contract)."""
    long_password = "a" * 73
    with pytest.raises(ValueError, match="at most 72 bytes"):
        hash_password(long_password)


def test_hash_password_exactly_72_bytes_succeeds() -> None:
    """Exactly 72 bytes is allowed."""
    exact_72 = "a" * 72
    hashed = hash_password(exact_72)
    assert hashed
    assert verify_password(exact_72, hashed) is True


def test_verify_password_over_72_bytes_raises_value_error() -> None:
    """Verification also enforces 72-byte limit."""
    valid_hash = hash_password("short")
    long_plain = "b" * 73
    with pytest.raises(ValueError, match="at most 72 bytes"):
        verify_password(long_plain, valid_hash)
