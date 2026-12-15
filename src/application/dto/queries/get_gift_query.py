from pydantic import BaseModel, Field


class GetGiftQuery(BaseModel):
    owner_username: str = Field(min_length=1)
    gift_id: str = Field(min_length=1)
