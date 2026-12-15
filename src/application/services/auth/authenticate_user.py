from collections.abc import Callable

from src.application.dto.commands.login_command import LoginCommand
from src.domain.entities.user import User
from src.domain.errors.invalid_credentials_error import InvalidCredentialsError
from src.domain.repositories.user_repository import UserRepository


class AuthenticateUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: Callable[[str], str],
    ) -> None:
        self._user_repository = user_repository
        self._password_hasher = password_hasher

    def execute(self, command: LoginCommand) -> User:
        if not command.password:
            raise InvalidCredentialsError()
        hashed_password = self._password_hasher(command.password)
        user = self._user_repository.get_by_credentials(command.username, hashed_password)
        if user is None:
            raise InvalidCredentialsError()
        return user
