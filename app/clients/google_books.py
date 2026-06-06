from dataclasses import dataclass

import httpx

from app.core.config import settings
from app.core.exceptions import not_found


@dataclass(frozen=True)
class GoogleBookMetadata:
    isbn: str
    title: str
    authors: str | None
    publisher: str | None
    published_date: str | None
    description: str | None
    thumbnail_url: str | None


class GoogleBooksClient:
    async def fetch_by_isbn(self, isbn: str) -> GoogleBookMetadata:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(settings.google_books_api_url, params={"q": f"isbn:{isbn}"})
            response.raise_for_status()

        payload = response.json()
        items = payload.get("items") or []
        if not items:
            raise not_found("Book metadata not found for ISBN")

        volume = items[0].get("volumeInfo", {})
        image_links = volume.get("imageLinks") or {}
        authors = volume.get("authors") or []

        return GoogleBookMetadata(
            isbn=isbn,
            title=volume.get("title") or "Untitled",
            authors=", ".join(authors) if authors else None,
            publisher=volume.get("publisher"),
            published_date=volume.get("publishedDate"),
            description=volume.get("description"),
            thumbnail_url=image_links.get("thumbnail") or image_links.get("smallThumbnail"),
        )
