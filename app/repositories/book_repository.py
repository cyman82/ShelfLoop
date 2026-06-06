from sqlalchemy import Select, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.book import Book, BookStatus


class BookRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, book_id: int) -> Book | None:
        result = await self.session.execute(select(Book).where(Book.id == book_id))
        return result.scalar_one_or_none()

    async def get_by_owner_and_isbn(self, *, owner_id: int, isbn: str) -> Book | None:
        result = await self.session.execute(
            select(Book).where(Book.owner_id == owner_id, Book.isbn == isbn)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        *,
        isbn: str,
        title: str,
        authors: str | None,
        publisher: str | None,
        published_date: str | None,
        description: str | None,
        thumbnail_url: str | None,
        owner_id: int,
        society_id: int,
    ) -> Book:
        book = Book(
            isbn=isbn,
            title=title,
            authors=authors,
            publisher=publisher,
            published_date=published_date,
            description=description,
            thumbnail_url=thumbnail_url,
            owner_id=owner_id,
            society_id=society_id,
        )
        self.session.add(book)
        await self.session.flush()
        return book

    async def search_in_society(self, *, society_id: int, query: str) -> list[Book]:
        pattern = f"%{query}%"
        statement: Select[tuple[Book]] = select(Book).where(
            Book.society_id == society_id,
            or_(Book.title.ilike(pattern), Book.authors.ilike(pattern), Book.isbn.ilike(pattern)),
        )
        result = await self.session.execute(statement.order_by(Book.created_at.desc()))
        return list(result.scalars().all())

    async def list_available_in_society(self, *, society_id: int) -> list[Book]:
        result = await self.session.execute(
            select(Book)
            .where(Book.society_id == society_id, Book.status == BookStatus.AVAILABLE)
            .order_by(Book.created_at.desc())
        )
        return list(result.scalars().all())

    async def set_status(self, book: Book, status: BookStatus) -> Book:
        book.status = status
        await self.session.flush()
        return book
