"""Password hashing (PBKDF2-HMAC-SHA256 with a random salt)."""
import hashlib
import hmac
import os

ITERATIONS = 600_000


def hash_password(password, salt=None):
    """Return 'salt$hash' as hex text."""
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"


def check_password(password, stored):
    """True if password matches a value made by hash_password."""
    salt_hex = stored.split("$")[0]
    return hmac.compare_digest(hash_password(password, bytes.fromhex(salt_hex)), stored)
