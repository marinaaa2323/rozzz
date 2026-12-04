from datetime import datetime

from pydantic import EmailStr, Field

from app.models.user import UserRole
from app.schemas.common import ORMModel


class UserCreate(ORMModel):
    email: EmailStr
    password_hash: str = Field(min_length=8)
    full_name: str = Field(min_length=1, max_length=255)
    role: UserRole = UserRole.CLIENT


class UserResourceResponse(ORMModel):
    id: int
    title: str
    type: str
    is_active: bool


class UserResponse(ORMModel):
    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    created_at: datetime
    resources: list[UserResourceResponse] = []


class ResourceOwnerResponse(ORMModel):
    id: int
    full_name: str
    email: EmailStr


class UserUpdate(ORMModel):
    email: EmailStr | None = None
    password_hash: str | None = Field(default=None, min_length=8)
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    role: UserRole | None = None
