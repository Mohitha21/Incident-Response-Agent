"""Session-only demo authentication adapter.

Replace these functions with the real authentication backend before production.
"""

import hashlib
import hmac
import secrets
from collections.abc import Mapping, MutableMapping

DEMO_USERNAME = "demo@incidentiq.local"
DEMO_PASSWORD = "IncidentIQ123!"
PASSWORD_HASH_ITERATIONS = 310_000


class PasswordResetNotConfiguredError(RuntimeError):
    """Raised when the frontend has no password-reset service to call."""


def authenticate_user(
    username: str,
    password: str,
    accounts: Mapping[str, dict[str, str]],
) -> bool:
    """Authenticate the demo account or an account created in this session."""
    normalized_username = username.strip().casefold()
    if normalized_username == DEMO_USERNAME:
        return hmac.compare_digest(
            password.encode("utf-8"),
            DEMO_PASSWORD.encode("utf-8"),
        )

    account = accounts.get(normalized_username)
    if account is None:
        return False
    salt = bytes.fromhex(account["password_salt"])
    candidate_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    ).hex()
    return hmac.compare_digest(candidate_hash, account["password_hash"])


def get_user_profile(
    username: str | None,
    accounts: Mapping[str, dict[str, str]],
) -> dict[str, str] | None:
    """Return display-safe profile fields without exposing credential data."""
    if not username:
        return None

    normalized_username = username.strip().casefold()
    if normalized_username == DEMO_USERNAME:
        return {
            "full_name": "IncidentIQ Demo User",
            "email": DEMO_USERNAME,
            "phone": "Not provided",
            "account_type": "Built-in demo account",
        }

    account = accounts.get(normalized_username)
    if account is None:
        return None
    return {
        "full_name": account.get("full_name", "Name not provided"),
        "email": account.get("email", username.strip()),
        "phone": account.get("phone", "Not provided"),
        "account_type": "Session-only account",
    }


def register_user(
    accounts: MutableMapping[str, dict[str, str]],
    *,
    full_name: str,
    email: str,
    phone: str,
    password: str,
) -> bool:
    """Create a session-only demo account; passwords are stored as salted hashes."""
    normalized_email = email.strip().casefold()
    if normalized_email == DEMO_USERNAME or normalized_email in accounts:
        return False

    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    ).hex()
    accounts[normalized_email] = {
        "full_name": full_name.strip(),
        "email": email.strip(),
        "phone": phone.strip(),
        "password_salt": salt.hex(),
        "password_hash": password_hash,
    }
    return True


def request_password_reset(email: str) -> None:
    """Integration point for the backend's password-reset request operation."""
    raise PasswordResetNotConfiguredError(
        "Password reset is not configured. No reset email was sent."
    )
