from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.user import UserProfile

router = APIRouter()


@router.get("/me", response_model=UserProfile)
async def profile(current_user: Annotated[User, Depends(get_current_user)]) -> UserProfile:
    return current_user
