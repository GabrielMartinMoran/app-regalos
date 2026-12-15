from src.application.dto.commands.update_gift_command import UpdateGiftCommand
from src.application.dto.results.operation_result import OperationResult
from src.domain.errors.gift_not_found_error import GiftNotFoundError
from src.domain.repositories.gift_repository import GiftRepository


class UpdateGiftUseCase:
    def __init__(self, gift_repository: GiftRepository) -> None:
        self._gift_repository = gift_repository

    def execute(self, command: UpdateGiftCommand) -> OperationResult:
        gift = self._gift_repository.get(command.username, command.gift_id)
        if gift is None:
            raise GiftNotFoundError()
        self._gift_repository.update(gift.with_details(command.name, command.detail))
        return OperationResult()
