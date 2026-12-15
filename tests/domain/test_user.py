import pytest
from pydantic import ValidationError

from src.domain.entities.user import User


@pytest.mark.parametrize(
    ("raw_groups", "expected_groups"),
    [
        (1, frozenset({1})),
        ("1,2", frozenset({1, 2})),
        (" 2 , 3 ", frozenset({2, 3})),
        (["1", "4"], frozenset({1, 4})),
        ("", frozenset()),
        (None, frozenset()),
    ],
)
def test_user_normalizes_legacy_groups(
    raw_groups: object,
    expected_groups: frozenset[int],
) -> None:
    user = User.model_validate(
        {
            "username": "alice",
            "hashed_password": "hash",
            "name": "Alice",
            "groups": raw_groups,
        }
    )

    assert user.groups == expected_groups


def test_user_rejects_non_integer_group() -> None:
    with pytest.raises(ValidationError):
        User.model_validate(
            {
                "username": "alice",
                "hashed_password": "hash",
                "name": "Alice",
                "groups": "admin",
            }
        )
