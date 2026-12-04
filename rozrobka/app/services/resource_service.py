import json

from sqlalchemy.orm import Session

from app.models.resource import Resource
from app.repositories.resource_repository import ResourceRepository
from app.schemas.resource import ResourceCreate


class ResourceService:
    def __init__(self, session: Session) -> None:
        self.repository = ResourceRepository(session)

    def create(self, payload: ResourceCreate) -> Resource:
        return self.repository.add(
            Resource(
                owner_id=payload.owner_id,
                type=payload.type,
                title=payload.title,
                description=payload.description,
                photos_json=json.dumps(payload.photos),
                hourly_price=payload.hourly_price,
            )
        )

    def list_active(self) -> list[Resource]:
        return self.repository.list_active()
