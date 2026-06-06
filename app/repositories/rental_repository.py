from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.rental import Rental, RentalStatus


class RentalRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, rental_id: int) -> Rental | None:
        result = await self.session.execute(
            select(Rental).where(Rental.id == rental_id).options(selectinload(Rental.book))
        )
        return result.scalar_one_or_none()

    async def get_active_for_book(self, book_id: int) -> Rental | None:
        result = await self.session.execute(
            select(Rental).where(
                Rental.book_id == book_id,
                Rental.status.in_([RentalStatus.PENDING, RentalStatus.APPROVED]),
            )
        )
        return result.scalar_one_or_none()

    async def create(self, *, book_id: int, requester_id: int, owner_id: int) -> Rental:
        rental = Rental(book_id=book_id, requester_id=requester_id, owner_id=owner_id)
        self.session.add(rental)
        await self.session.flush()
        return rental

    async def set_status(self, rental: Rental, status: RentalStatus) -> Rental:
        rental.status = status
        await self.session.flush()
        return rental
