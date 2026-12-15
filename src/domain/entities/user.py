from collections.abc import Iterable

from pydantic import BaseModel, ConfigDict, Field, field_validator


class User(BaseModel):
    model_config = ConfigDict(frozen=True)

    username: str = Field(min_length=1)
    hashed_password: str = Field(min_length=1)
    name: str = Field(min_length=1)
    groups: frozenset[int] = Field(default_factory=frozenset)

    @field_validator("groups", mode="before")
    @classmethod
    def _parse_groups(cls, value: object) -> frozenset[int]:
        if value is None:
            return frozenset()
        if isinstance(value, bool):
            raise ValueError("groups must contain integers")
        if isinstance(value, int):
            return frozenset({value})
        if isinstance(value, str):
            return _parse_group_string(value)
        if isinstance(value, Iterable):
            return frozenset(_parse_group_item(item) for item in value)
        raise ValueError("groups is not valid")


def _parse_group_string(value: str) -> frozenset[int]:
    stripped = value.strip()
    if not stripped:
        return frozenset()
    return frozenset(_parse_group_item(token) for token in stripped.split(","))


def _parse_group_item(item: object) -> int:
    if isinstance(item, bool):
        raise ValueError("groups must contain integers")
    if isinstance(item, int):
        return item
    if isinstance(item, str):
        stripped = item.strip()
        if not stripped:
            raise ValueError("groups must contain integers")
        return int(stripped)
    raise ValueError("groups must contain integers")
