from pydantic import BaseModel, Field, field_validator


class UpdateGiftCommand(BaseModel):
    username: str = Field(min_length=1)
    gift_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    detail: str = ""

    @field_validator("detail", mode="before")
    @classmethod
    def _normalize_detail(cls, value: object) -> object:
        return "" if value is None else value
