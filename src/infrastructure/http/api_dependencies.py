from dataclasses import dataclass

from src.application.services.auth.authenticate_user import AuthenticateUserUseCase
from src.application.services.gifts.claim_gift import ClaimGiftUseCase
from src.application.services.gifts.create_gift import CreateGiftUseCase
from src.application.services.gifts.delete_gift import DeleteGiftUseCase
from src.application.services.gifts.get_gift import GetGiftUseCase
from src.application.services.gifts.list_claimed_gifts import ListClaimedGiftsUseCase
from src.application.services.gifts.list_own_gifts import ListOwnGiftsUseCase
from src.application.services.gifts.list_user_gifts import ListUserGiftsUseCase
from src.application.services.gifts.unclaim_gift import UnclaimGiftUseCase
from src.application.services.gifts.update_gift import UpdateGiftUseCase
from src.application.services.users.get_user import GetUserUseCase
from src.application.services.users.list_users import ListUsersUseCase
from src.infrastructure.security.token_service import TokenService


@dataclass(frozen=True)
class ApiDependencies:
    authenticate_user: AuthenticateUserUseCase
    list_users: ListUsersUseCase
    get_user: GetUserUseCase
    create_gift: CreateGiftUseCase
    update_gift: UpdateGiftUseCase
    delete_gift: DeleteGiftUseCase
    claim_gift: ClaimGiftUseCase
    unclaim_gift: UnclaimGiftUseCase
    list_own_gifts: ListOwnGiftsUseCase
    get_gift: GetGiftUseCase
    list_user_gifts: ListUserGiftsUseCase
    list_claimed_gifts: ListClaimedGiftsUseCase
    token_service: TokenService
