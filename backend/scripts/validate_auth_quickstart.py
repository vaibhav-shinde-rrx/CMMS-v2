#!/usr/bin/env python3
"""
Validate auth quickstart: login, GET /users/me, refresh, logout, change-password.
Run with backend up and seed applied. Uses same email/password as backend/app/db/init_db.py (SYSTEM_EMAIL and seed password).
Usage: from backend/ run: uv run python scripts/validate_auth_quickstart.py [BASE_URL]
Default BASE_URL=http://localhost:8000
Exit 0 if all steps pass; 1 otherwise.
"""

import json
import sys
from pathlib import Path

try:
    import httpx
except ImportError:
    print("Need httpx: uv add httpx", file=sys.stderr)
    sys.exit(1)

from app.db.init_db import SYSTEM_EMAIL

BASE_URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
EMAIL = SYSTEM_EMAIL
PASSWORD = "SystemPass1!"
NEW_PASSWORD = "NewSystemPass2!"


def main() -> int:
    client = httpx.Client(timeout=15.0)
    try:
        # 1. Login
        r = client.post(
            f"{BASE_URL}/api/v1/auth/login",
            json={"email": EMAIL, "password": PASSWORD},
        )
        if r.status_code != 200:
            print(f"FAIL login: {r.status_code} {r.text}", file=sys.stderr)
            return 1
        data = r.json()
        access_token = data.get("access_token")
        refresh_token = data.get("refresh_token")
        if not access_token or not refresh_token:
            print("FAIL login: missing access_token or refresh_token", file=sys.stderr)
            return 1
        print("OK login")

        # 2. GET /users/me
        r = client.get(
            f"{BASE_URL}/api/v1/users/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if r.status_code != 200:
            print(f"FAIL GET /users/me: {r.status_code} {r.text}", file=sys.stderr)
            return 1
        me = r.json()
        if me.get("email") != EMAIL or "permissions" not in me:
            print("FAIL GET /users/me: unexpected body", file=sys.stderr)
            return 1
        print("OK GET /users/me")

        # 3. Refresh
        r = client.post(
            f"{BASE_URL}/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        if r.status_code != 200:
            print(f"FAIL refresh: {r.status_code} {r.text}", file=sys.stderr)
            return 1
        new_data = r.json()
        new_refresh = new_data.get("refresh_token")
        if not new_refresh:
            print("FAIL refresh: no new refresh_token", file=sys.stderr)
            return 1
        print("OK refresh")

        # 4. Reuse old refresh token -> 401
        r = client.post(
            f"{BASE_URL}/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        if r.status_code != 401:
            print(f"FAIL refresh rotation: expected 401 got {r.status_code}", file=sys.stderr)
            return 1
        print("OK refresh rotation (old token 401)")

        # 5. Logout (use new refresh token)
        r = client.post(
            f"{BASE_URL}/api/v1/auth/logout",
            json={"refresh_token": new_refresh},
        )
        if r.status_code != 204:
            print(f"FAIL logout: {r.status_code} {r.text}", file=sys.stderr)
            return 1
        print("OK logout")

        # 6. Change password (use access token from first login or refresh; use latest)
        access_for_change = new_data.get("access_token") or access_token
        r = client.post(
            f"{BASE_URL}/api/v1/auth/change-password",
            headers={"Authorization": f"Bearer {access_for_change}"},
            json={"currentPassword": PASSWORD, "newPassword": NEW_PASSWORD},
        )
        if r.status_code not in (200, 204):
            print(f"FAIL change-password: {r.status_code} {r.text}", file=sys.stderr)
            return 1
        print("OK change-password")

        # 7. Login with new password
        r = client.post(
            f"{BASE_URL}/api/v1/auth/login",
            json={"email": EMAIL, "password": NEW_PASSWORD},
        )
        if r.status_code != 200:
            print(f"FAIL login with new password: {r.status_code} {r.text}", file=sys.stderr)
            return 1
        restore_token = r.json().get("access_token")
        print("OK login with new password")

        # 8. Restore original password for future runs
        r = client.post(
            f"{BASE_URL}/api/v1/auth/change-password",
            headers={"Authorization": f"Bearer {restore_token}"},
            json={"currentPassword": NEW_PASSWORD, "newPassword": PASSWORD},
        )
        if r.status_code not in (200, 204):
            print(f"WARN restore password: {r.status_code}", file=sys.stderr)
        else:
            print("OK password restored to SystemPass1!")

        print("All quickstart validation steps passed.")
        return 0
    except httpx.ConnectError as e:
        print(f"FAIL connection to {BASE_URL}: {e}", file=sys.stderr)
        return 1
    finally:
        client.close()


if __name__ == "__main__":
    sys.exit(main())
