from atexit import register

from flask import Flask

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
from src.config.settings import Settings
from src.infrastructure.helpers.id_generator import generate_unique_id
from src.infrastructure.http.api_dependencies import ApiDependencies
from src.infrastructure.http.app import create_http_app
from src.infrastructure.persistence.database import Database
from src.infrastructure.repositories.sqlite_gift_repository import SqliteGiftRepository
from src.infrastructure.repositories.sqlite_user_repository import SqliteUserRepository
from src.infrastructure.security.password_hasher import hash_password
from src.infrastructure.security.token_service import TokenService


def create_app(settings: Settings) -> Flask:
    database = Database.connect(settings.database_url)
    register(database.dispose)
    user_repository = SqliteUserRepository(database)
    gift_repository = SqliteGiftRepository(database)
    token_service = TokenService(settings.jwt_secret.get_secret_value())
    dependencies = ApiDependencies(
        authenticate_user=AuthenticateUserUseCase(user_repository, hash_password),
        list_users=ListUsersUseCase(user_repository),
        get_user=GetUserUseCase(user_repository),
        create_gift=CreateGiftUseCase(gift_repository, generate_unique_id),
        update_gift=UpdateGiftUseCase(gift_repository),
        delete_gift=DeleteGiftUseCase(gift_repository),
        claim_gift=ClaimGiftUseCase(gift_repository),
        unclaim_gift=UnclaimGiftUseCase(gift_repository),
        list_own_gifts=ListOwnGiftsUseCase(gift_repository),
        get_gift=GetGiftUseCase(gift_repository),
        list_user_gifts=ListUserGiftsUseCase(gift_repository, user_repository),
        list_claimed_gifts=ListClaimedGiftsUseCase(gift_repository, user_repository),
        token_service=token_service,
    )
    return create_http_app(dependencies, settings.client_app_folder)
