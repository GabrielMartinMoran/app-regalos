from pydantic import BaseModel, Field


class ListClaimedGiftsQuery(BaseModel):
    username: str = Field(min_length=1)
