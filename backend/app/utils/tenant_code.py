"""TenantCode generation: unique, URL-safe, short string. Per research.md §1."""

import secrets


def generate_tenant_code() -> str:
    """
    Generate a URL-safe, short tenant code (e.g. 8 chars). Uniqueness must be
    enforced by caller (e.g. repository get_by_tenant_code + retry on conflict).
    """
    return secrets.token_urlsafe(6).replace("-", "x")[:10]
