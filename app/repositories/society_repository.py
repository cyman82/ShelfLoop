from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.society import Society


class SocietyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, society_id: int) -> Society | None:
        result = await self.session.execute(select(Society).where(Society.id == society_id))
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Society | None:
        result = await self.session.execute(select(Society).where(Society.name == name))
        return result.scalar_one_or_none()

    async def get_with_members(self, society_id: int) -> Society | None:
        result = await self.session.execute(
            select(Society).where(Society.id == society_id).options(selectinload(Society.members))
        )
        return result.scalar_one_or_none()

    async def create(self, *, name: str, description: str | None, created_by_id: int) -> Society:
        society = Society(name=name, description=description, created_by_id=created_by_id)
        self.session.add(society)
        await self.session.flush()
        return society
