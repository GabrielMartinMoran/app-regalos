from flask import Blueprint, Response, jsonify

from src.application.dto.commands.login_command import LoginCommand
from src.application.services.auth.authenticate_user import AuthenticateUserUseCase
from src.infrastructure.http.request_payload import get_json_object
from src.infrastructure.security.token_service import TokenService


def create_auth_blueprint(
    authenticate_user: AuthenticateUserUseCase,
    token_service: TokenService,
) -> Blueprint:
    blueprint = Blueprint("auth", __name__, url_prefix="/api/auth")

    @blueprint.post("/login")
    def login() -> Response:
        command = LoginCommand.model_validate(get_json_object())
        user = authenticate_user.execute(command)
        return jsonify({"token": token_service.issue(user.username)})

    return blueprint
