from src.application.dto.commands.unclaim_gift_command import UnclaimGiftCommand
from src.application.dto.results.operation_result import OperationResult
from src.domain.errors.forbidden_operation_error import ForbiddenOperationError
from src.domain.errors.gift_not_found_error import GiftNotFoundError
from src.domain.repositories.gift_repository import GiftRepository


class UnclaimGiftUseCase:
    def __init__(self, gift_repository: GiftRepository) -> None:
        self._gift_repository = gift_repository

    def execute(self, command: UnclaimGiftCommand) -> OperationResult:
        if command.actor_username == command.owner_username:
            raise ForbiddenOperationError()
        gift = self._gift_repository.get_by_id(command.gift_id)
        if gift is None:
            raise GiftNotFoundError()
        self._gift_repository.update(gift.unclaimed_by(command.actor_username))
        return OperationResult()
