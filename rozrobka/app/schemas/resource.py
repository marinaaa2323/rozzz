from datetime import datetime

from pydantic import Field

from app.models.resource import ResourceType
from app.schemas.common import ORMModel


class ResourceCreate(ORMModel):
    owner_id: int
    type: ResourceType
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    photos: list[str] = Field(default_factory=list)
    hourly_price: float = Field(ge=0)


class ResourceResponse(ORMModel):
    id: int
    owner_id: int
    type: ResourceType
    title: str
    description: str | None
    photos_json: str
    hourly_price: float
    is_active: bool
    created_at: datetime
