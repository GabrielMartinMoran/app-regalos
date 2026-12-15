from collections.abc import Iterable

from src.domain.entities.gift import Gift
from src.domain.entities.user import User
from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.mappers.gift_mapper import gift_to_record
from src.infrastructure.persistence.mappers.user_mapper import user_to_record
from src.infrastructure.security.password_hasher import hash_password


def insert_user(
    database: Database,
    username: str,
    *,
    password: str = "secret",
    name: str = "Test User",
    groups: Iterable[int] = (),
) -> User:
    user = User(
        username=username,
        hashed_password=hash_password(password),
        name=name,
        groups=frozenset(groups),
    )
    with database.session() as session:
        session.add(user_to_record(user))
        session.commit()
    return user


def insert_gift(
    database: Database,
    gift_id: str,
    *,
    username: str,
    name: str = "Test Gift",
    detail: str = "Test detail",
    claimer: str | None = None,
) -> Gift:
    gift = Gift(
        gift_id=gift_id,
        name=name,
        detail=detail,
        username=username,
        claimer=claimer,
    )
    with database.session() as session:
        session.add(gift_to_record(gift))
        session.commit()
    return gift
