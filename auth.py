"""
auth.py — password hashing helpers for Feel Brew.

Uses only the Python standard library (hashlib + secrets), so there's
nothing extra to pip install. PBKDF2-HMAC-SHA256 with a random salt
per user and 200,000 iterations.
"""

import hashlib
import secrets
from typing import Optional, Tuple

_ITERATIONS = 200_000


def hash_password(password: str, salt_hex: Optional[str] = None) -> Tuple[str, str]:
    """Returns (hash_hex, salt_hex). Generates a new random salt if none given."""
    if salt_hex is None:
        salt_hex = secrets.token_hex(16)
    salt_bytes = bytes.fromhex(salt_hex)
    hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, _ITERATIONS)
    return hash_bytes.hex(), salt_hex


def verify_password(password: str, hash_hex: str, salt_hex: str) -> bool:
    candidate_hash, _ = hash_password(password, salt_hex)
    return secrets.compare_digest(candidate_hash, hash_hex)
