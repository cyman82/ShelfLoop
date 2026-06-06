from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.book import BookStatus


class BookAddByISBN(BaseModel):
    isbn: str = Field(min_length=10, max_length=32)


class BookRead(BaseModel):
    id: int
    isbn: str
    title: str
    authors: str | None
    publisher: str | None
    published_date: str | None
    description: str | None
    thumbnail_url: str | None
    status: BookStatus
    owner_id: int
    society_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BookSearchParams(BaseModel):
    q: str = Field(min_length=1, max_length=120)
