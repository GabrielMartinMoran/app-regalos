from collections.abc import Callable

from src.application.dto.commands.create_gift_command import CreateGiftCommand
from src.application.dto.results.operation_result import OperationResult
from src.domain.entities.gift import Gift
from src.domain.repositories.gift_repository import GiftRepository


class CreateGiftUseCase:
    def __init__(
        self,
        gift_repository: GiftRepository,
        id_generator: Callable[[], str],
    ) -> None:
        self._gift_repository = gift_repository
        self._id_generator = id_generator

    def execute(self, command: CreateGiftCommand) -> OperationResult:
        gift = Gift(
            gift_id=self._id_generator(),
            name=command.name,
            detail=command.detail,
            username=command.username,
        )
        self._gift_repository.add(gift)
        return OperationResult()
