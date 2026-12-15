from hashlib import sha256


def hash_password(password: str) -> str:
    # Legacy SHA-256 format is preserved so existing accounts keep working.
    return sha256(password.encode("utf-8")).hexdigest()
