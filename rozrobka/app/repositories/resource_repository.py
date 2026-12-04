from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.resource import Resource


class ResourceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, resource_id: int) -> Resource | None:
        statement = (
            select(Resource).where(Resource.id == resource_id).options(joinedload(Resource.owner))
        )
        return self.session.scalar(statement)

    def list_active(self) -> list[Resource]:
        statement = select(Resource).where(Resource.is_active.is_(True)).order_by(Resource.id)
        return list(self.session.scalars(statement))

    def add(self, resource: Resource) -> Resource:
        self.session.add(resource)
        self.session.commit()
        self.session.refresh(resource)
        return resource

    def update(self, resource: Resource) -> Resource:
        self.session.commit()
        self.session.refresh(resource)
        return resource

    def delete(self, resource: Resource) -> None:
        self.session.delete(resource)
        self.session.commit()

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
        statement = select(Resource).options(joinedload(Resource.owner))
        count_statement = select(func.count(Resource.id))

        if active is not None:
            statement = statement.where(Resource.is_active.is_(active))
            count_statement = count_statement.where(Resource.is_active.is_(active))
        if resource_type:
            statement = statement.where(Resource.type == resource_type)
            count_statement = count_statement.where(Resource.type == resource_type)
        if search:
            pattern = f"%{search}%"
            statement = statement.where(Resource.title.ilike(pattern))
            count_statement = count_statement.where(Resource.title.ilike(pattern))

        sort_columns = {
            "id": Resource.id,
            "title": Resource.title,
            "hourly_price": Resource.hourly_price,
            "created_at": Resource.created_at,
        }
        sort_column = sort_columns[sort_by]
        statement = statement.order_by(
            sort_column.desc() if sort_order == "desc" else sort_column.asc()
        )
        statement = statement.offset((page - 1) * page_size).limit(page_size)

        total = self.session.scalar(count_statement) or 0
        return list(self.session.scalars(statement).unique()), total
