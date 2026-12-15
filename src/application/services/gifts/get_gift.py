from src.application.dto.queries.get_gift_query import GetGiftQuery
from src.domain.entities.gift import Gift
from src.domain.errors.gift_not_found_error import GiftNotFoundError
from src.domain.repositories.gift_repository import GiftRepository


class GetGiftUseCase:
    def __init__(self, gift_repository: GiftRepository) -> None:
        self._gift_repository = gift_repository

    def execute(self, query: GetGiftQuery) -> Gift:
        gift = self._gift_repository.get(query.owner_username, query.gift_id)
        if gift is None:
            raise GiftNotFoundError()
        return gift
