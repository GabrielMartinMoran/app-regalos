from sqlalchemy import select

from src.domain.entities.user import User
from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.mappers.user_mapper import user_to_domain
from src.infrastructure.persistence.orm.user_record import UserRecord


class SqliteUserRepository:
    def __init__(self, database: Database) -> None:
        self._database = database

    def get_by_credentials(self, username: str, hashed_password: str) -> User | None:
        with self._database.session() as session:
            record = session.scalar(
                select(UserRecord).where(
                    UserRecord.username == username,
                    UserRecord.hashed_password == hashed_password,
                )
            )
            return user_to_domain(record) if record is not None else None

    def get_by_username(self, username: str) -> User | None:
        with self._database.session() as session:
            record = session.get(UserRecord, username)
            return user_to_domain(record) if record is not None else None

    def get_by_groups(self, groups: frozenset[int]) -> list[User]:
        if not groups:
            return []
        with self._database.session() as session:
            records = session.scalars(select(UserRecord)).all()
            return [
                user_to_domain(record)
                for record in records
                if any(group in groups for group in record.groups)
            ]
