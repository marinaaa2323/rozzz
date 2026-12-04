from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.review import Review


class ReviewRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_by_resource(self, resource_id: int) -> list[Review]:
        statement = (
            select(Review)
            .where(Review.resource_id == resource_id)
            .order_by(Review.created_at.desc())
        )
        return list(self.session.scalars(statement))

    def add(self, review: Review) -> Review:
        self.session.add(review)
        self.session.commit()
        self.session.refresh(review)
        return review
