from src.application.dto.queries.list_users_query import ListUsersQuery
from src.domain.entities.user import User
from src.domain.errors.user_not_found_error import UserNotFoundError
from src.domain.repositories.user_repository import UserRepository


class ListUsersUseCase:
    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    def execute(self, query: ListUsersQuery) -> list[User]:
        actor = self._user_repository.get_by_username(query.actor_username)
        if actor is None:
            raise UserNotFoundError()
        return self._user_repository.get_by_groups(actor.groups)
