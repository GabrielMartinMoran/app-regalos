from src.domain.entities.user import User


def present_user(user: User) -> dict[str, object]:
    return {
        "username": user.username,
        "name": user.name,
        "groups": sorted(user.groups),
    }
