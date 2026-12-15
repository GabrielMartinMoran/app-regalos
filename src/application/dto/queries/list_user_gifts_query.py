from pydantic import BaseModel, Field


class ListUserGiftsQuery(BaseModel):
    actor_username: str = Field(min_length=1)
    owner_username: str = Field(min_length=1)
