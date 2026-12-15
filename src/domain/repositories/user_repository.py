from typing import Protocol

from src.domain.entities.user import User


class UserRepository(Protocol):
    def get_by_credentials(self, username: str, hashed_password: str) -> User | None: ...

    def get_by_username(self, username: str) -> User | None: ...

    def get_by_groups(self, groups: frozenset[int]) -> list[User]: ...
