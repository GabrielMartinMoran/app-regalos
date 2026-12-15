from src.infrastructure.security.token_service import TokenService


def test_token_service_round_trips_username_from_bearer_header() -> None:
    service = TokenService("secret")

    header = service.issue("alice")

    assert service.username_from_header(header) == "alice"


def test_token_service_returns_none_when_header_is_missing() -> None:
    service = TokenService("secret")

    assert service.username_from_header(None) is None


def test_token_service_returns_none_when_token_is_invalid() -> None:
    service = TokenService("secret")

    assert service.username_from_header("Bearer invalid") is None
