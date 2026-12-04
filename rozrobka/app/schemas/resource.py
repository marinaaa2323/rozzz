from datetime import datetime

from pydantic import Field

from app.models.resource import ResourceType
from app.schemas.common import ORMModel
from app.schemas.user import ResourceOwnerResponse


class ResourceCreate(ORMModel):
    owner_id: int
    type: ResourceType
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    photos: list[str] = Field(default_factory=list)
    hourly_price: float = Field(ge=0)


class ResourceUpdate(ORMModel):
    type: ResourceType | None = None
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    photos: list[str] | None = None
    hourly_price: float | None = Field(default=None, ge=0)
    is_active: bool | None = None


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
    owner: ResourceOwnerResponse
