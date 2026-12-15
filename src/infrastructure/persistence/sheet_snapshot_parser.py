from pydantic import ValidationError

from src.domain.entities.gift import Gift
from src.domain.entities.user import User
from src.infrastructure.persistence.sheet_snapshot import SheetSnapshot
from src.infrastructure.persistence.sheet_snapshot_error import SheetSnapshotError


def parse_sheet_snapshot(payload: object) -> SheetSnapshot:
    if not isinstance(payload, dict):
        raise SheetSnapshotError("Snapshot must be a JSON object")
    raw_users = payload.get("Users")
    raw_gifts = payload.get("Gifts")
    if not isinstance(raw_users, list) or not isinstance(raw_gifts, list):
        raise SheetSnapshotError("Snapshot must contain Users and Gifts lists")
    users = [_parse_user(row, index) for index, row in enumerate(raw_users)]
    gifts = [_parse_gift(row, index) for index, row in enumerate(raw_gifts)]
    _ensure_unique_usernames(users)
    _ensure_unique_gift_ids(gifts)
    _ensure_user_references(users, gifts)
    return SheetSnapshot(users=users, gifts=gifts)


def _parse_user(row: object, index: int) -> User:
    if not isinstance(row, dict):
        raise SheetSnapshotError(f"Invalid user row at index {index}")
    try:
        return User.model_validate(
            {
                "username": row.get("username"),
                "hashed_password": row.get("hashed_password"),
                "name": row.get("name"),
                "groups": row.get("groups", []),
            }
        )
    except ValidationError as error:
        raise SheetSnapshotError(f"Invalid user row at index {index}: {error}") from error


def _parse_gift(row: object, index: int) -> Gift:
    if not isinstance(row, dict):
        raise SheetSnapshotError(f"Invalid gift row at index {index}")
    try:
        return Gift.model_validate(
            {
                "gift_id": row.get("gift_id"),
                "name": row.get("name"),
                "detail": row.get("detail"),
                "username": row.get("username"),
                "claimer": row.get("claimer"),
            }
        )
    except ValidationError as error:
        raise SheetSnapshotError(f"Invalid gift row at index {index}: {error}") from error


def _ensure_unique_usernames(users: list[User]) -> None:
    usernames = [user.username for user in users]
    if len(usernames) != len(set(usernames)):
        raise SheetSnapshotError("Snapshot contains duplicate usernames")


def _ensure_unique_gift_ids(gifts: list[Gift]) -> None:
    gift_ids = [gift.gift_id for gift in gifts]
    if len(gift_ids) != len(set(gift_ids)):
        raise SheetSnapshotError("Snapshot contains duplicate gift ids")


def _ensure_user_references(users: list[User], gifts: list[Gift]) -> None:
    usernames = {user.username for user in users}
    for gift in gifts:
        if gift.username not in usernames:
            raise SheetSnapshotError(
                f"Gift {gift.gift_id} references unknown owner {gift.username}"
            )
        if gift.claimer is not None and gift.claimer not in usernames:
            raise SheetSnapshotError(
                f"Gift {gift.gift_id} references unknown claimer {gift.claimer}"
            )
