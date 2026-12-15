from pydantic import BaseModel, Field


class GetUserQuery(BaseModel):
    username: str = Field(min_length=1)
