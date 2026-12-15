from sqlalchemy import func, select

from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.import_summary import ImportSummary
from src.infrastructure.persistence.mappers.gift_mapper import gift_to_record
from src.infrastructure.persistence.mappers.user_mapper import user_to_record
from src.infrastructure.persistence.orm.gift_record import GiftRecord
from src.infrastructure.persistence.orm.user_record import UserRecord
from src.infrastructure.persistence.sheet_snapshot import SheetSnapshot
from src.infrastructure.persistence.sheet_snapshot_error import SheetSnapshotError


def import_sheet_snapshot(
    database: Database,
    snapshot: SheetSnapshot,
    *,
    dry_run: bool = False,
) -> ImportSummary:
    with database.session() as session:
        existing_users = session.scalar(select(func.count()).select_from(UserRecord)) or 0
        existing_gifts = session.scalar(select(func.count()).select_from(GiftRecord)) or 0
        if existing_users or existing_gifts:
            raise SheetSnapshotError("Destination database is not empty")
        if not dry_run:
            session.add_all([user_to_record(user) for user in snapshot.users])
            session.flush()
            session.add_all([gift_to_record(gift) for gift in snapshot.gifts])
            session.commit()
    return ImportSummary(
        users=len(snapshot.users),
        gifts=len(snapshot.gifts),
        claimed_gifts=sum(1 for gift in snapshot.gifts if gift.claimer is not None),
    )
