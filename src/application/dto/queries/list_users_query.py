from pydantic import BaseModel, Field


class ListUsersQuery(BaseModel):
    actor_username: str = Field(min_length=1)
