from src.application.dto.results.gift_with_users import GiftWithUsers
from src.domain.entities.gift import Gift
from src.infrastructure.http.presenters.user_presenter import present_user


def present_gift(gift: Gift) -> dict[str, object]:
    return {
        "gift_id": gift.gift_id,
        "name": gift.name,
        "detail": gift.detail,
        "claimer": gift.claimer,
        "username": gift.username,
    }


def present_gift_with_users(item: GiftWithUsers) -> dict[str, object]:
    gift_dict = present_gift(item.gift)
    gift_dict["claimer"] = present_user(item.claimer) if item.claimer is not None else None
    gift_dict["user"] = present_user(item.user)
    return gift_dict
