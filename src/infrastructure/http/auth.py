from flask import request

from src.domain.errors.forbidden_operation_error import ForbiddenOperationError
from src.infrastructure.security.token_service import TokenService


def require_authenticated_username(token_service: TokenService) -> str:
    username = token_service.username_from_header(request.headers.get("Authorization"))
    if username is None:
        raise ForbiddenOperationError()
    return username
