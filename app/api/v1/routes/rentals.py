from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.rental import RentalRead, RentalRequestCreate
from app.services.rental_service import RentalService

router = APIRouter()


@router.post("", response_model=RentalRead, status_code=status.HTTP_201_CREATED)
async def request_rental(
    payload: RentalRequestCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> RentalRead:
    return await RentalService(session).request(
        current_user=current_user,
        book_id=payload.book_id,
    )


@router.post("/{rental_id}/approve", response_model=RentalRead)
async def approve_rental(
    rental_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> RentalRead:
    return await RentalService(session).approve(current_user=current_user, rental_id=rental_id)


@router.post("/{rental_id}/reject", response_model=RentalRead)
async def reject_rental(
    rental_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> RentalRead:
    return await RentalService(session).reject(current_user=current_user, rental_id=rental_id)


@router.post("/{rental_id}/return", response_model=RentalRead)
async def return_rental(
    rental_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> RentalRead:
    return await RentalService(session).return_book(current_user=current_user, rental_id=rental_id)
