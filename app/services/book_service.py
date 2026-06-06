from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.google_books import GoogleBooksClient
from app.core.exceptions import bad_request, conflict, forbidden, not_found
from app.models.book import Book
from app.models.user import User
from app.repositories.book_repository import BookRepository


class BookService:
    def __init__(
        self,
        session: AsyncSession,
        google_books: GoogleBooksClient | None = None,
    ) -> None:
        self.session = session
        self.books = BookRepository(session)
        self.google_books = google_books or GoogleBooksClient()

    async def add_by_isbn(self, *, current_user: User, isbn: str) -> Book:
        if current_user.society_id is None:
            raise bad_request("Join a society before adding books")

        existing = await self.books.get_by_owner_and_isbn(owner_id=current_user.id, isbn=isbn)
        if existing:
            raise conflict("You already added this ISBN")

        metadata = await self.google_books.fetch_by_isbn(isbn)
        book = await self.books.create(
            isbn=metadata.isbn,
            title=metadata.title,
            authors=metadata.authors,
            publisher=metadata.publisher,
            published_date=metadata.published_date,
            description=metadata.description,
            thumbnail_url=metadata.thumbnail_url,
            owner_id=current_user.id,
            society_id=current_user.society_id,
        )
        await self.session.commit()
        await self.session.refresh(book)
        return book

    async def search(self, *, current_user: User, query: str) -> list[Book]:
        if current_user.society_id is None:
            raise bad_request("Join a society before searching books")
        return await self.books.search_in_society(society_id=current_user.society_id, query=query)

    async def available(self, *, current_user: User) -> list[Book]:
        if current_user.society_id is None:
            raise bad_request("Join a society before viewing books")
        return await self.books.list_available_in_society(society_id=current_user.society_id)

    async def get_visible_book(self, *, current_user: User, book_id: int) -> Book:
        book = await self.books.get_by_id(book_id)
        if not book:
            raise not_found("Book not found")
        if current_user.society_id is None or book.society_id != current_user.society_id:
            raise forbidden("Book is not visible in your society")
        return book
