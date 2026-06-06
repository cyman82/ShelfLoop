from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserRead


class SocietyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=500)


class SocietyRead(BaseModel):
    id: int
    name: str
    description: str | None
    created_by_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SocietyMembers(BaseModel):
    society: SocietyRead
    members: list[UserRead]
