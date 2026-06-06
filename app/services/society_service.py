from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import conflict, forbidden, not_found
from app.models.society import Society
from app.models.user import User
from app.repositories.society_repository import SocietyRepository
from app.repositories.user_repository import UserRepository


class SocietyService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.societies = SocietyRepository(session)
        self.users = UserRepository(session)

    async def create(self, *, current_user: User, name: str, description: str | None) -> Society:
        if current_user.society_id is not None:
            raise conflict("User already belongs to a society")

        existing = await self.societies.get_by_name(name)
        if existing:
            raise conflict("Society name is already taken")

        society = await self.societies.create(
            name=name,
            description=description,
            created_by_id=current_user.id,
        )
        await self.users.set_society(current_user, society.id)
        await self.session.commit()
        await self.session.refresh(society)
        return society

    async def join(self, *, current_user: User, society_id: int) -> Society:
        if current_user.society_id is not None:
            raise conflict("User already belongs to a society")

        society = await self.societies.get_by_id(society_id)
        if not society:
            raise not_found("Society not found")

        await self.users.set_society(current_user, society.id)
        await self.session.commit()
        return society

    async def members(self, *, current_user: User, society_id: int) -> Society:
        if current_user.society_id != society_id:
            raise forbidden("You can only view members of your society")

        society = await self.societies.get_with_members(society_id)
        if not society:
            raise not_found("Society not found")
        return society
