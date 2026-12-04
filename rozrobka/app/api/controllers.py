from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.models.resource import Resource
from app.models.user import User
from app.schemas.common import HealthResponse
from app.schemas.resource import ResourceCreate, ResourceResponse
from app.schemas.user import UserCreate, UserResponse
from app.services.resource_service import ResourceService
from app.services.user_service import UserService

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["Стан системи"],
    summary="Перевірка стану",
    description="Повертає ознаку працездатності застосунку.",
)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post(
    "/users",
    response_model=UserResponse,
    status_code=201,
    tags=["Користувачі"],
    summary="Створити користувача",
)
def create_user(payload: UserCreate, session: Session = Depends(get_db_session)) -> User:
    return UserService(session).create(payload)


@router.get(
    "/users",
    response_model=list[UserResponse],
    tags=["Користувачі"],
    summary="Список користувачів",
)
def list_users(session: Session = Depends(get_db_session)) -> list[User]:
    return UserService(session).list()


@router.post(
    "/resources",
    response_model=ResourceResponse,
    status_code=201,
    tags=["Ресурси"],
    summary="Додати ресурс",
)
def create_resource(
    payload: ResourceCreate, session: Session = Depends(get_db_session)
) -> Resource:
    return ResourceService(session).create(payload)


@router.get(
    "/resources",
    response_model=list[ResourceResponse],
    tags=["Ресурси"],
    summary="Список ресурсів",
)
def list_resources(session: Session = Depends(get_db_session)) -> list[Resource]:
    return ResourceService(session).list_active()
