from pydantic import BaseModel, Field


class ClaimGiftCommand(BaseModel):
    actor_username: str = Field(min_length=1)
    owner_username: str = Field(min_length=1)
    gift_id: str = Field(min_length=1)
