import pytest

from src.infrastructure.persistence.sheet_snapshot_error import SheetSnapshotError
from src.infrastructure.persistence.sheet_snapshot_parser import parse_sheet_snapshot


def test_parse_sheet_snapshot_normalizes_legacy_rows() -> None:
    snapshot = parse_sheet_snapshot(
        {
            "Users": [
                {
                    "username": "alice",
                    "hashed_password": "hash-alice",
                    "name": "Alice",
                    "groups": "1,2",
                },
                {
                    "username": "bob",
                    "hashed_password": "hash-bob",
                    "name": "Bob",
                    "groups": 2,
                },
            ],
            "Gifts": [
                {
                    "gift_id": "gift-1",
                    "name": "Book",
                    "detail": None,
                    "username": "alice",
                    "claimer": "",
                },
                {
                    "gift_id": "gift-2",
                    "name": "Mug",
                    "detail": "Blue",
                    "username": "bob",
                    "claimer": "alice",
                },
            ],
        }
    )

    assert [user.username for user in snapshot.users] == ["alice", "bob"]
    assert snapshot.users[0].groups == frozenset({1, 2})
    assert snapshot.gifts[0].claimer is None
    assert snapshot.gifts[0].detail == ""
    assert snapshot.gifts[1].claimer == "alice"


def test_parse_sheet_snapshot_rejects_duplicate_usernames() -> None:
    payload = {
        "Users": [
            {"username": "alice", "hashed_password": "a", "name": "A", "groups": []},
            {"username": "alice", "hashed_password": "b", "name": "B", "groups": []},
        ],
        "Gifts": [],
    }

    with pytest.raises(SheetSnapshotError, match="duplicate usernames"):
        parse_sheet_snapshot(payload)


def test_parse_sheet_snapshot_rejects_unknown_gift_owner() -> None:
    payload = {
        "Users": [{"username": "alice", "hashed_password": "a", "name": "A", "groups": []}],
        "Gifts": [
            {
                "gift_id": "gift-1",
                "name": "Book",
                "detail": "",
                "username": "unknown",
                "claimer": None,
            }
        ],
    }

    with pytest.raises(SheetSnapshotError, match="unknown owner"):
        parse_sheet_snapshot(payload)
