class InvalidCredentialsError(Exception):
    def __init__(self) -> None:
        super().__init__("Forbidden")
