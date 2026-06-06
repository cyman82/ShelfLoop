from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.rental import RentalStatus
from app.schemas.book import BookRead


class RentalRequestCreate(BaseModel):
    book_id: int


class RentalRead(BaseModel):
    id: int
    book_id: int
    requester_id: int
    owner_id: int
    status: RentalStatus
    requested_at: datetime
    decided_at: datetime | None
    returned_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class RentalDetail(RentalRead):
    book: BookRead
