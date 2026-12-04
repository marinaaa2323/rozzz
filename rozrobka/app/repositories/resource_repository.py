from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.resource import Resource


class ResourceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, resource_id: int) -> Resource | None:
        return self.session.get(Resource, resource_id)

    def list_active(self) -> list[Resource]:
        statement = select(Resource).where(Resource.is_active.is_(True)).order_by(Resource.id)
        return list(self.session.scalars(statement))

    def add(self, resource: Resource) -> Resource:
        self.session.add(resource)
        self.session.commit()
        self.session.refresh(resource)
        return resource
