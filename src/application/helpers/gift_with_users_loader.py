from src.application.dto.results.gift_with_users import GiftWithUsers
from src.domain.entities.gift import Gift
from src.domain.entities.user import User
from src.domain.errors.user_not_found_error import UserNotFoundError
from src.domain.repositories.user_repository import UserRepository


def load_gifts_with_users(
    gifts: list[Gift],
    user_repository: UserRepository,
) -> list[GiftWithUsers]:
    users_by_username: dict[str, User] = {}
    results: list[GiftWithUsers] = []
    for gift in gifts:
        owner = _get_user(gift.username, user_repository, users_by_username)
        claimer = None
        if gift.claimer is not None:
            claimer = _get_user(gift.claimer, user_repository, users_by_username)
        results.append(GiftWithUsers(gift=gift, user=owner, claimer=claimer))
    return results


def _get_user(
    username: str,
    user_repository: UserRepository,
    users_by_username: dict[str, User],
) -> User:
    if username in users_by_username:
        return users_by_username[username]
    user = user_repository.get_by_username(username)
    if user is None:
        raise UserNotFoundError()
    users_by_username[username] = user
    return user
