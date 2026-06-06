from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import bad_request, conflict, forbidden, not_found
from app.models.book import BookStatus
from app.models.rental import Rental, RentalStatus
from app.models.user import User
from app.repositories.book_repository import BookRepository
from app.repositories.rental_repository import RentalRepository


class RentalService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.books = BookRepository(session)
        self.rentals = RentalRepository(session)

    async def request(self, *, current_user: User, book_id: int) -> Rental:
        if current_user.society_id is None:
            raise bad_request("Join a society before renting books")

        book = await self.books.get_by_id(book_id)
        if not book:
            raise not_found("Book not found")
        if book.society_id != current_user.society_id:
            raise forbidden("Book is not visible in your society")
        if book.owner_id == current_user.id:
            raise bad_request("Users cannot rent their own books")
        if book.status != BookStatus.AVAILABLE:
            raise conflict("Book is not available")

        active_rental = await self.rentals.get_active_for_book(book.id)
        if active_rental:
            raise conflict("Book already has an active rental")

        rental = await self.rentals.create(
            book_id=book.id,
            requester_id=current_user.id,
            owner_id=book.owner_id,
        )
        await self.session.commit()
        await self.session.refresh(rental)
        return rental

    async def approve(self, *, current_user: User, rental_id: int) -> Rental:
        rental = await self._get_owned_pending_rental(current_user=current_user, rental_id=rental_id)
        book = await self.books.get_by_id(rental.book_id)
        if not book:
            raise not_found("Book not found")
        if book.status != BookStatus.AVAILABLE:
            raise conflict("Book is not available")

        rental.status = RentalStatus.APPROVED
        rental.decided_at = datetime.now(UTC)
        book.status = BookStatus.RENTED
        await self.session.commit()
        await self.session.refresh(rental)
        return rental

    async def reject(self, *, current_user: User, rental_id: int) -> Rental:
        rental = await self._get_owned_pending_rental(current_user=current_user, rental_id=rental_id)
        rental.status = RentalStatus.REJECTED
        rental.decided_at = datetime.now(UTC)
        await self.session.commit()
        await self.session.refresh(rental)
        return rental

    async def return_book(self, *, current_user: User, rental_id: int) -> Rental:
        rental = await self.rentals.get_by_id(rental_id)
        if not rental:
            raise not_found("Rental not found")
        if rental.requester_id != current_user.id and rental.owner_id != current_user.id:
            raise forbidden("Only the requester or owner can return this rental")
        if rental.status != RentalStatus.APPROVED:
            raise bad_request("Only approved rentals can be returned")

        book = await self.books.get_by_id(rental.book_id)
        if not book:
            raise not_found("Book not found")

        rental.status = RentalStatus.RETURNED
        rental.returned_at = datetime.now(UTC)
        book.status = BookStatus.AVAILABLE
        await self.session.commit()
        await self.session.refresh(rental)
        return rental

    async def _get_owned_pending_rental(self, *, current_user: User, rental_id: int) -> Rental:
        rental = await self.rentals.get_by_id(rental_id)
        if not rental:
            raise not_found("Rental not found")
        if rental.owner_id != current_user.id:
            raise forbidden("Only the book owner can decide this rental")
        if rental.status != RentalStatus.PENDING:
            raise bad_request("Only pending rentals can be decided")
        return rental
