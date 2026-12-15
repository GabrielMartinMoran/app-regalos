from flask import Blueprint, Response, jsonify

from src.application.dto.queries.get_user_query import GetUserQuery
from src.application.dto.queries.list_users_query import ListUsersQuery
from src.application.services.users.get_user import GetUserUseCase
from src.application.services.users.list_users import ListUsersUseCase
from src.infrastructure.http.auth import require_authenticated_username
from src.infrastructure.http.presenters.user_presenter import present_user
from src.infrastructure.security.token_service import TokenService


def create_user_blueprint(
    list_users: ListUsersUseCase,
    get_user: GetUserUseCase,
    token_service: TokenService,
) -> Blueprint:
    blueprint = Blueprint("users", __name__, url_prefix="/api")

    @blueprint.get("/users")
    def list_users_endpoint() -> Response:
        actor = require_authenticated_username(token_service)
        users = list_users.execute(ListUsersQuery(actor_username=actor))
        return jsonify([present_user(user) for user in users])

    @blueprint.get("/users/<username>")
    def get_user_endpoint(username: str) -> Response:
        require_authenticated_username(token_service)
        user = get_user.execute(GetUserQuery(username=username))
        return jsonify(present_user(user))

    return blueprint
