from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    society_id: Mapped[int | None] = mapped_column(
        ForeignKey("societies.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    society: Mapped["Society | None"] = relationship(
        back_populates="members",
        foreign_keys=[society_id],
    )
    books: Mapped[list["Book"]] = relationship(back_populates="owner")
    rentals_requested: Mapped[list["Rental"]] = relationship(
        back_populates="requester",
        foreign_keys="Rental.requester_id",
    )
