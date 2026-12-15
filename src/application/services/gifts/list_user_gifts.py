from src.application.dto.queries.list_user_gifts_query import ListUserGiftsQuery
from src.application.dto.results.gift_with_users import GiftWithUsers
from src.application.helpers.gift_with_users_loader import load_gifts_with_users
from src.domain.errors.forbidden_operation_error import ForbiddenOperationError
from src.domain.repositories.gift_repository import GiftRepository
from src.domain.repositories.user_repository import UserRepository


class ListUserGiftsUseCase:
    def __init__(
        self,
        gift_repository: GiftRepository,
        user_repository: UserRepository,
    ) -> None:
        self._gift_repository = gift_repository
        self._user_repository = user_repository

    def execute(self, query: ListUserGiftsQuery) -> list[GiftWithUsers]:
        if query.actor_username == query.owner_username:
            raise ForbiddenOperationError()
        gifts = self._gift_repository.list_by_username(query.owner_username)
        return load_gifts_with_users(gifts, self._user_repository)
