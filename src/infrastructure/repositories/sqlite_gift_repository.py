from sqlalchemy import select

from src.domain.entities.gift import Gift
from src.domain.errors.gift_not_found_error import GiftNotFoundError
from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.mappers.gift_mapper import gift_to_domain, gift_to_record
from src.infrastructure.persistence.orm.gift_record import GiftRecord


class SqliteGiftRepository:
    def __init__(self, database: Database) -> None:
        self._database = database

    def add(self, gift: Gift) -> None:
        with self._database.session() as session:
            session.add(gift_to_record(gift))
            session.commit()

    def get(self, username: str, gift_id: str) -> Gift | None:
        with self._database.session() as session:
            record = session.scalar(
                select(GiftRecord).where(
                    GiftRecord.username == username,
                    GiftRecord.gift_id == gift_id,
                )
            )
            return gift_to_domain(record) if record is not None else None

    def get_by_id(self, gift_id: str) -> Gift | None:
        with self._database.session() as session:
            record = session.get(GiftRecord, gift_id)
            return gift_to_domain(record) if record is not None else None

    def list_by_username(self, username: str) -> list[Gift]:
        with self._database.session() as session:
            records = session.scalars(
                select(GiftRecord).where(GiftRecord.username == username)
            ).all()
            return [gift_to_domain(record) for record in records]

    def list_by_claimer(self, username: str) -> list[Gift]:
        with self._database.session() as session:
            records = session.scalars(
                select(GiftRecord).where(GiftRecord.claimer == username)
            ).all()
            return [gift_to_domain(record) for record in records]

    def update(self, gift: Gift) -> None:
        with self._database.session() as session:
            record = session.get(GiftRecord, gift.gift_id)
            if record is None:
                raise GiftNotFoundError()
            record.name = gift.name
            record.detail = gift.detail
            record.claimer = gift.claimer
            session.commit()

    def delete(self, gift_id: str) -> None:
        with self._database.session() as session:
            record = session.get(GiftRecord, gift_id)
            if record is not None:
                session.delete(record)
                session.commit()
