from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.domain.errors.gift_already_claimed_error import GiftAlreadyClaimedError
from src.domain.errors.gift_not_claimed_error import GiftNotClaimedError


class Gift(BaseModel):
    model_config = ConfigDict(frozen=True)

    gift_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    detail: str = ""
    username: str = Field(min_length=1)
    claimer: str | None = None

    @field_validator("detail", mode="before")
    @classmethod
    def _normalize_detail(cls, value: object) -> object:
        return "" if value is None else value

    @field_validator("claimer", mode="before")
    @classmethod
    def _normalize_claimer(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    def with_details(self, name: str, detail: str) -> "Gift":
        return Gift(
            gift_id=self.gift_id,
            name=name,
            detail=detail,
            username=self.username,
            claimer=self.claimer,
        )

    def claimed_by(self, username: str) -> "Gift":
        if self.claimer is not None:
            raise GiftAlreadyClaimedError()
        return Gift(
            gift_id=self.gift_id,
            name=self.name,
            detail=self.detail,
            username=self.username,
            claimer=username,
        )

    def unclaimed_by(self, username: str) -> "Gift":
        if self.claimer != username:
            raise GiftNotClaimedError()
        return Gift(
            gift_id=self.gift_id,
            name=self.name,
            detail=self.detail,
            username=self.username,
            claimer=None,
        )
