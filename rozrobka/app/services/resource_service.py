import json

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.resource import Resource
from app.repositories.resource_repository import ResourceRepository
from app.repositories.user_repository import UserRepository
from app.schemas.resource import ResourceCreate, ResourceUpdate


class ResourceService:
    def __init__(self, session: Session) -> None:
        self.repository = ResourceRepository(session)

    def create(self, payload: ResourceCreate) -> Resource:
        if not UserRepository(self.repository.session).get_by_id(payload.owner_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Вказаний власник ресурсу не знайдено",
            )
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

    def get(self, resource_id: int) -> Resource:
        resource = self.repository.get_by_id(resource_id)
        if not resource:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ресурс не знайдено")
        return resource

    def list(
        self,
        *,
        page: int,
        page_size: int,
        active: bool | None,
        resource_type: str | None,
        search: str | None,
        sort_by: str,
        sort_order: str,
    ) -> tuple[list[Resource], int]:
        return self.repository.list(
            page=page,
            page_size=page_size,
            active=active,
            resource_type=resource_type,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    def update(self, resource_id: int, payload: ResourceUpdate) -> Resource:
        resource = self.get(resource_id)
        updates = payload.model_dump(exclude_unset=True)
        if "photos" in updates:
            updates["photos_json"] = json.dumps(updates.pop("photos"))
        for field, value in updates.items():
            setattr(resource, field, value)
        return self.repository.update(resource)

    def delete(self, resource_id: int) -> None:
        resource = self.get(resource_id)
        self.repository.delete(resource)
