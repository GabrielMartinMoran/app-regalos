from pydantic import BaseModel, Field


class DeleteGiftCommand(BaseModel):
    username: str = Field(min_length=1)
    gift_id: str = Field(min_length=1)
