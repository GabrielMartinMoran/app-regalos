import datetime
import hashlib
import secrets

_UNIQUE_ID_BASE_LENGTH = 40
_UNIQUE_ID_IDENTIFIER = "00"
_TIMESTAMP_MULTIPLIER = 1_000_000
_HASH_ALGORITHM_VERSION = 0
_HEX_CHARS = "0123456789abcdef"


def generate_id(key: str) -> str:
    key_bytes = key.encode("utf-8")
    version = format(_HASH_ALGORITHM_VERSION, "02x")
    return hashlib.sha1(key_bytes).hexdigest() + version


def generate_unique_id() -> str:
    timestamp = _get_hex_timestamp()
    random_size = _UNIQUE_ID_BASE_LENGTH - len(timestamp)
    random_part = "".join(secrets.choice(_HEX_CHARS) for _ in range(random_size))
    return (timestamp + random_part)[:_UNIQUE_ID_BASE_LENGTH] + _UNIQUE_ID_IDENTIFIER


def _get_hex_timestamp() -> str:
    timestamp = datetime.datetime.now(datetime.UTC).timestamp()
    full_timestamp = int(timestamp * _TIMESTAMP_MULTIPLIER)
    return format(full_timestamp, "x")
