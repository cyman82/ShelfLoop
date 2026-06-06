from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.book import BookAddByISBN, BookRead
from app.services.book_service import BookService

router = APIRouter()


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED)
async def add_book_by_isbn(
    payload: BookAddByISBN,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> BookRead:
    return await BookService(session).add_by_isbn(current_user=current_user, isbn=payload.isbn)


@router.get("/search", response_model=list[BookRead])
async def search_books(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    q: Annotated[str, Query(min_length=1, max_length=120)],
) -> list[BookRead]:
    return await BookService(session).search(current_user=current_user, query=q)


@router.get("/available", response_model=list[BookRead])
async def list_available_books(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> list[BookRead]:
    return await BookService(session).available(current_user=current_user)
