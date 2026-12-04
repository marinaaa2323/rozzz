from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate


class UserService:
    def __init__(self, session: Session) -> None:
        self.repository = UserRepository(session)

    def create(self, payload: UserCreate) -> User:
        if self.repository.get_by_email(str(payload.email)):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

        return self.repository.add(
            User(
                email=str(payload.email),
                password_hash=payload.password_hash,
                full_name=payload.full_name,
                role=payload.role,
            )
        )

    def list(self) -> list[User]:
        return self.repository.list()
