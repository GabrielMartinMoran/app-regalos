class GiftAlreadyClaimedError(Exception):
    def __init__(self) -> None:
        super().__init__("Gift already claimed")
