from flask import Blueprint, Response, jsonify

from src.application.dto.commands.claim_gift_command import ClaimGiftCommand
from src.application.dto.commands.create_gift_command import CreateGiftCommand
from src.application.dto.commands.delete_gift_command import DeleteGiftCommand
from src.application.dto.commands.unclaim_gift_command import UnclaimGiftCommand
from src.application.dto.commands.update_gift_command import UpdateGiftCommand
from src.application.dto.queries.get_gift_query import GetGiftQuery
from src.application.dto.queries.list_claimed_gifts_query import ListClaimedGiftsQuery
from src.application.dto.queries.list_own_gifts_query import ListOwnGiftsQuery
from src.application.dto.queries.list_user_gifts_query import ListUserGiftsQuery
from src.infrastructure.http.api_dependencies import ApiDependencies
from src.infrastructure.http.auth import require_authenticated_username
from src.infrastructure.http.presenters.gift_presenter import (
    present_gift,
    present_gift_with_users,
)
from src.infrastructure.http.request_payload import get_json_object


def create_gift_blueprint(dependencies: ApiDependencies) -> Blueprint:
    blueprint = Blueprint("gifts", __name__, url_prefix="/api")
    token_service = dependencies.token_service

    @blueprint.post("/gifts")
    def create_gift_endpoint() -> tuple[Response, int]:
        actor = require_authenticated_username(token_service)
        payload = get_json_object()
        command = CreateGiftCommand.model_validate(
            {
                "username": actor,
                "name": payload.get("name"),
                "detail": payload.get("detail"),
            }
        )
        dependencies.create_gift.execute(command)
        return jsonify({}), 201

    @blueprint.put("/gifts")
    def update_gift_endpoint() -> Response:
        actor = require_authenticated_username(token_service)
        payload = get_json_object()
        command = UpdateGiftCommand.model_validate(
            {
                "username": actor,
                "gift_id": payload.get("gift_id"),
                "name": payload.get("name"),
                "detail": payload.get("detail"),
            }
        )
        dependencies.update_gift.execute(command)
        return jsonify({})

    @blueprint.get("/gifts")
    def list_own_gifts_endpoint() -> Response:
        actor = require_authenticated_username(token_service)
        gifts = dependencies.list_own_gifts.execute(ListOwnGiftsQuery(username=actor))
        return jsonify([present_gift(gift) for gift in gifts])

    @blueprint.get("/gifts/claims")
    def list_claimed_gifts_endpoint() -> Response:
        actor = require_authenticated_username(token_service)
        gifts = dependencies.list_claimed_gifts.execute(ListClaimedGiftsQuery(username=actor))
        return jsonify([present_gift_with_users(item) for item in gifts])

    @blueprint.get("/gifts/<username>")
    def list_user_gifts_endpoint(username: str) -> Response:
        actor = require_authenticated_username(token_service)
        gifts = dependencies.list_user_gifts.execute(
            ListUserGiftsQuery(actor_username=actor, owner_username=username)
        )
        return jsonify([present_gift_with_users(item) for item in gifts])

    @blueprint.get("/gifts/<username>/<gift_id>")
    def get_gift_endpoint(username: str, gift_id: str) -> Response:
        require_authenticated_username(token_service)
        gift = dependencies.get_gift.execute(GetGiftQuery(owner_username=username, gift_id=gift_id))
        return jsonify(present_gift(gift))

    @blueprint.delete("/gifts/<gift_id>")
    def delete_gift_endpoint(gift_id: str) -> Response:
        actor = require_authenticated_username(token_service)
        dependencies.delete_gift.execute(DeleteGiftCommand(username=actor, gift_id=gift_id))
        return jsonify({})

    @blueprint.post("/gifts/<username>/<gift_id>/claim")
    def claim_gift_endpoint(username: str, gift_id: str) -> Response:
        actor = require_authenticated_username(token_service)
        dependencies.claim_gift.execute(
            ClaimGiftCommand(
                actor_username=actor,
                owner_username=username,
                gift_id=gift_id,
            )
        )
        return jsonify({})

    @blueprint.post("/gifts/<username>/<gift_id>/unclaim")
    def unclaim_gift_endpoint(username: str, gift_id: str) -> Response:
        actor = require_authenticated_username(token_service)
        dependencies.unclaim_gift.execute(
            UnclaimGiftCommand(
                actor_username=actor,
                owner_username=username,
                gift_id=gift_id,
            )
        )
        return jsonify({})

    return blueprint
