from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.booking import Booking
    from app.models.review import Review
    from app.models.user import User


class ResourceType(StrEnum):
    ROOM = "room"
    WORKPLACE = "workplace"
    ACCOMMODATION = "accommodation"
    EQUIPMENT = "equipment"


class Resource(Base):
    __tablename__ = "resources"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    type: Mapped[ResourceType] = mapped_column(Enum(ResourceType), index=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text())
    photos_json: Mapped[str] = mapped_column(Text(), default="[]")
    hourly_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(UTC), server_default=func.now()
    )

    owner: Mapped[User] = relationship(back_populates="resources")
    bookings: Mapped[list[Booking]] = relationship(back_populates="resource")
    reviews: Mapped[list[Review]] = relationship(back_populates="resource")
