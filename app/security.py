"""Password hashing (PBKDF2) and signed session tokens (HMAC).

The session cookie carries a signed user id, so no server-side session
store is needed.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets

from .config import SECRET_KEY

ITERATIONS = 120_000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), ITERATIONS
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$")
    except ValueError:
        return False
    candidate = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), ITERATIONS
    ).hex()
    return hmac.compare_digest(candidate, digest)


def make_token(user_id: int) -> str:
    sig = hmac.new(
        SECRET_KEY.encode(), str(user_id).encode(), hashlib.sha256
    ).hexdigest()
    return f"{user_id}.{sig}"


def read_token(token: str | None) -> int | None:
    if not token or "." not in token:
        return None
    uid, sig = token.split(".", 1)
    expected = hmac.new(
        SECRET_KEY.encode(), uid.encode(), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        return int(uid)
    except ValueError:
        return None
