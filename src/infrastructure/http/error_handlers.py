from flask import Flask, Response, current_app, jsonify
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException

from src.domain.errors.forbidden_operation_error import ForbiddenOperationError
from src.domain.errors.gift_already_claimed_error import GiftAlreadyClaimedError
from src.domain.errors.gift_not_claimed_error import GiftNotClaimedError
from src.domain.errors.gift_not_found_error import GiftNotFoundError
from src.domain.errors.invalid_credentials_error import InvalidCredentialsError
from src.domain.errors.user_not_found_error import UserNotFoundError


def register_error_handlers(app: Flask) -> None:
    app.register_error_handler(ValidationError, _handle_validation_error)
    app.register_error_handler(UserNotFoundError, _handle_user_not_found)
    app.register_error_handler(GiftNotFoundError, _handle_gift_not_found)
    app.register_error_handler(GiftAlreadyClaimedError, _handle_gift_already_claimed)
    app.register_error_handler(GiftNotClaimedError, _handle_gift_not_claimed)
    app.register_error_handler(InvalidCredentialsError, _handle_forbidden)
    app.register_error_handler(ForbiddenOperationError, _handle_forbidden)
    app.register_error_handler(Exception, _handle_unexpected_error)


def _handle_validation_error(error: ValidationError) -> tuple[Response, int]:
    first_error = error.errors()[0]
    location = ".".join(str(part) for part in first_error["loc"])
    message = first_error["msg"]
    return jsonify({"message": f"{location}: {message}" if location else message}), 400


def _handle_user_not_found(_error: Exception) -> tuple[Response, int]:
    return jsonify({"message": "User not found"}), 400


def _handle_gift_not_found(_error: Exception) -> tuple[Response, int]:
    return jsonify({"message": "Gift not found"}), 400


def _handle_gift_already_claimed(_error: Exception) -> tuple[Response, int]:
    return jsonify({"message": "Gift already claimed"}), 400


def _handle_gift_not_claimed(_error: Exception) -> tuple[Response, int]:
    return jsonify({"message": "Gift not claimed"}), 400


def _handle_forbidden(_error: Exception) -> tuple[Response, int]:
    return jsonify({"message": "Forbidden"}), 403


def _handle_unexpected_error(error: Exception) -> HTTPException | tuple[Response, int]:
    if isinstance(error, HTTPException):
        return error
    current_app.logger.exception("Unhandled error", exc_info=error)
    return jsonify({"message": "Internal server error"}), 500
