import string

from src.infrastructure.helpers.id_generator import generate_id, generate_unique_id

HEX_DIGITS = set(string.hexdigits.lower())


def test_generate_unique_id_returns_hex_identifier_with_legacy_suffix() -> None:
    first_id = generate_unique_id()
    second_id = generate_unique_id()

    assert len(first_id) == 42
    assert set(first_id) <= HEX_DIGITS
    assert first_id.endswith("00")
    assert first_id != second_id


def test_generate_id_returns_sha1_hash_with_version_suffix() -> None:
    generated = generate_id("example")

    assert len(generated) == 42
    assert generated.endswith("00")
