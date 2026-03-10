"""Optimistic locking: compare UpdatedAt values in normalized form (UTC, microsecond precision)."""

from datetime import datetime, timezone


def updated_at_matches(
    entity_updated_at: datetime | None,
    body_updated_at: datetime | None,
) -> bool:
    """Return True if both values represent the same logical instant for optimistic lock.

    - Both None -> match (entity never updated, client sent null).
    - One None and the other not -> mismatch (409).
    - Both non-None -> normalize to UTC and compare at microsecond precision.
    """
    if entity_updated_at is None and body_updated_at is None:
        return True
    if entity_updated_at is None or body_updated_at is None:
        return False
    a = _to_utc_microsecond(entity_updated_at)
    b = _to_utc_microsecond(body_updated_at)
    return a == b


def _to_utc_microsecond(dt: datetime) -> datetime:
    """Normalize to UTC and ensure microsecond precision for comparison."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt.replace(microsecond=dt.microsecond)  # explicit microsecond (no nanosecond)
