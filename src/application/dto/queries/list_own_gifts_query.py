from pydantic import BaseModel, Field


class ListOwnGiftsQuery(BaseModel):
    username: str = Field(min_length=1)
