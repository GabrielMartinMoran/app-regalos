from src.application.dto.queries.list_own_gifts_query import ListOwnGiftsQuery
from src.domain.entities.gift import Gift
from src.domain.repositories.gift_repository import GiftRepository


class ListOwnGiftsUseCase:
    def __init__(self, gift_repository: GiftRepository) -> None:
        self._gift_repository = gift_repository

    def execute(self, query: ListOwnGiftsQuery) -> list[Gift]:
        return self._gift_repository.list_by_username(query.username)
