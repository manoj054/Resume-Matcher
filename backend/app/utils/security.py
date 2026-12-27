"""Scrypt password hashing, token generation, and password validation."""

import hashlib
import hmac
import os
import secrets


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1, dklen=32)
    return f"scrypt$16384$8$1${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if not stored_hash or not stored_hash.startswith("scrypt$"):
        return False
    try:
        _, n, r, p, salt_hex, expected_hex = stored_hash.split("$")
        expected = bytes.fromhex(expected_hex)
        actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=int(n), r=int(r), p=int(p), dklen=len(expected))
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def generate_secure_token(num_bytes: int = 32) -> str:
    return secrets.token_urlsafe(num_bytes)


def validate_password_strength(password: str) -> tuple[bool, str]:
    checks = [
        (len(password) >= 8, "Password must be at least 8 characters long."),
        (any(c.isupper() for c in password), "Password must contain an uppercase letter."),
        (any(c.islower() for c in password), "Password must contain a lowercase letter."),
        (any(c.isdigit() for c in password), "Password must contain a digit."),
    ]
    for ok, msg in checks:
        if not ok:
            return False, msg
    return True, ""
