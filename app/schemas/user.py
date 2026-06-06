from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class SocietySummary(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class UserRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    society_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserProfile(UserRead):
    society: SocietySummary | None = None
