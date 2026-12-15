from src.domain.entities.gift import Gift
from src.infrastructure.persistence.orm.gift_record import GiftRecord


def gift_to_domain(record: GiftRecord) -> Gift:
    return Gift(
        gift_id=record.gift_id,
        name=record.name,
        detail=record.detail,
        username=record.username,
        claimer=record.claimer,
    )


def gift_to_record(gift: Gift) -> GiftRecord:
    return GiftRecord(
        gift_id=gift.gift_id,
        username=gift.username,
        name=gift.name,
        detail=gift.detail,
        claimer=gift.claimer,
    )
