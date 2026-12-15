class GiftNotClaimedError(Exception):
    def __init__(self) -> None:
        super().__init__("Gift not claimed")
