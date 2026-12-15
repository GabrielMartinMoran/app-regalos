from src.domain.entities.user import User
from src.infrastructure.persistence.orm.user_record import UserRecord


def user_to_domain(record: UserRecord) -> User:
    return User(
        username=record.username,
        hashed_password=record.hashed_password,
        name=record.name,
        groups=frozenset(record.groups),
    )


def user_to_record(user: User) -> UserRecord:
    return UserRecord(
        username=user.username,
        hashed_password=user.hashed_password,
        name=user.name,
        groups=sorted(user.groups),
    )
