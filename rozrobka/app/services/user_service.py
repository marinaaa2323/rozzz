from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.auth_service import hash_password


class UserService:
    def __init__(self, session: Session) -> None:
        self.repository = UserRepository(session)

    def create(self, payload: UserCreate) -> User:
        if self.repository.get_by_email(str(payload.email)):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

        return self.repository.add(
            User(
                email=str(payload.email),
                password_hash=hash_password(payload.password),
                full_name=payload.full_name,
                role=payload.role,
            )
        )

    def list(self) -> list[User]:
        return self.repository.list()

    def get(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Користувача не знайдено"
            )
        return user

    def update(self, user_id: int, payload: UserUpdate) -> User:
        user = self.get(user_id)
        updates = payload.model_dump(exclude_unset=True)
        if "email" in updates:
            existing = self.repository.get_by_email(str(updates["email"]))
            if existing and existing.id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Email already exists"
                )
        if "password" in updates:
            updates["password_hash"] = hash_password(updates.pop("password"))
        for field, value in updates.items():
            setattr(user, field, value)
        return self.repository.update(user)

    def delete(self, user_id: int) -> None:
        user = self.get(user_id)
        self.repository.delete(user)
