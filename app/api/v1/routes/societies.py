from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.society import SocietyCreate, SocietyMembers, SocietyRead
from app.services.society_service import SocietyService

router = APIRouter()


@router.post("", response_model=SocietyRead, status_code=status.HTTP_201_CREATED)
async def create_society(
    payload: SocietyCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> SocietyRead:
    return await SocietyService(session).create(
        current_user=current_user,
        name=payload.name,
        description=payload.description,
    )


@router.post("/{society_id}/join", response_model=SocietyRead)
async def join_society(
    society_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> SocietyRead:
    return await SocietyService(session).join(current_user=current_user, society_id=society_id)


@router.get("/{society_id}/members", response_model=SocietyMembers)
async def view_members(
    society_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> SocietyMembers:
    society = await SocietyService(session).members(
        current_user=current_user,
        society_id=society_id,
    )
    return SocietyMembers(society=society, members=society.members)
