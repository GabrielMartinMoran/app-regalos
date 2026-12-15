import pytest
from sqlalchemy import func, select

from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.orm.gift_record import GiftRecord
from src.infrastructure.persistence.orm.user_record import UserRecord
from src.infrastructure.persistence.sheet_snapshot_error import SheetSnapshotError
from src.infrastructure.persistence.sheet_snapshot_importer import import_sheet_snapshot
from src.infrastructure.persistence.sheet_snapshot_parser import parse_sheet_snapshot

SAMPLE_PAYLOAD = {
    "Users": [
        {
            "username": "alice",
            "hashed_password": "hash-alice",
            "name": "Alice",
            "groups": "1",
        },
        {
            "username": "bob",
            "hashed_password": "hash-bob",
            "name": "Bob",
            "groups": ["1", "2"],
        },
    ],
    "Gifts": [
        {
            "gift_id": "gift-1",
            "name": "Book",
            "detail": "",
            "username": "alice",
            "claimer": "bob",
        }
    ],
}


def test_import_sheet_snapshot_inserts_all_records(database: Database) -> None:
    snapshot = parse_sheet_snapshot(SAMPLE_PAYLOAD)

    summary = import_sheet_snapshot(database, snapshot)

    assert summary.users == 2
    assert summary.gifts == 1
    assert summary.claimed_gifts == 1
    with database.session() as session:
        assert session.scalar(select(func.count()).select_from(UserRecord)) == 2
        assert session.scalar(select(func.count()).select_from(GiftRecord)) == 1


def test_import_sheet_snapshot_dry_run_does_not_write(database: Database) -> None:
    snapshot = parse_sheet_snapshot(SAMPLE_PAYLOAD)

    summary = import_sheet_snapshot(database, snapshot, dry_run=True)

    assert summary.users == 2
    with database.session() as session:
        assert session.scalar(select(func.count()).select_from(UserRecord)) == 0


def test_import_sheet_snapshot_rejects_non_empty_database(database: Database) -> None:
    snapshot = parse_sheet_snapshot(SAMPLE_PAYLOAD)
    import_sheet_snapshot(database, snapshot)

    with pytest.raises(SheetSnapshotError, match="not empty"):
        import_sheet_snapshot(database, snapshot)
