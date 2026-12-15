from dataclasses import dataclass

from src.domain.entities.gift import Gift
from src.domain.entities.user import User


@dataclass(frozen=True)
class GiftWithUsers:
    gift: Gift
    user: User
    claimer: User | None
