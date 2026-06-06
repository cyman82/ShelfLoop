from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import conflict, forbidden
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    async def register(self, *, email: str, full_name: str, password: str) -> User:
        existing = await self.users.get_by_email(email)
        if existing:
            raise conflict("Email is already registered")

        user = await self.users.create(
            email=email,
            full_name=full_name,
            hashed_password=hash_password(password),
        )
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def login(self, *, email: str, password: str) -> str:
        user = await self.users.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise forbidden("Invalid email or password")
        return create_access_token(subject=str(user.id))
