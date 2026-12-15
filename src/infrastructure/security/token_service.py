import jwt
from jwt import InvalidTokenError

_ALGORITHM = "HS256"
_BEARER_PREFIX = "Bearer "


class TokenService:
    def __init__(self, secret: str) -> None:
        self._secret = secret

    def issue(self, username: str) -> str:
        token = jwt.encode({"username": username}, self._secret, algorithm=_ALGORITHM)
        return f"{_BEARER_PREFIX}{token}"

    def username_from_header(self, header: str | None) -> str | None:
        if not header:
            return None
        token = header.removeprefix(_BEARER_PREFIX)
        try:
            payload = jwt.decode(token, self._secret, algorithms=[_ALGORITHM])
        except InvalidTokenError:
            return None
        username = payload.get("username")
        if not isinstance(username, str) or not username:
            return None
        return username
