from typing import Literal

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db_session
from app.models.resource import Resource
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshRequest, TokenPair
from app.schemas.common import HealthResponse, Page
from app.schemas.resource import ResourceCreate, ResourceResponse, ResourceUpdate
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.auth_service import AuthService
from app.services.external_exchange_service import exchange_service
from app.services.file_service import FileService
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
    "/auth/register",
    response_model=UserResponse,
    status_code=201,
    tags=["Автентифікація"],
    summary="Зареєструвати користувача",
)
def register(payload: UserCreate, session: Session = Depends(get_db_session)) -> User:
    return UserService(session).create(payload)


@router.post(
    "/auth/login",
    response_model=TokenPair,
    tags=["Автентифікація"],
    summary="Увійти та отримати токени",
)
def login(payload: LoginRequest, session: Session = Depends(get_db_session)) -> TokenPair:
    auth = AuthService(session)
    user = auth.authenticate(str(payload.email), payload.password)
    return TokenPair(
        access_token=auth.create_access_token(user),
        refresh_token=auth.create_refresh_token(user),
    )


@router.post(
    "/auth/refresh",
    response_model=TokenPair,
    tags=["Автентифікація"],
    summary="Оновити пару токенів",
)
def refresh(payload: RefreshRequest, session: Session = Depends(get_db_session)) -> TokenPair:
    access_token, refresh_token = AuthService(session).refresh_access_token(payload.refresh_token)
    return TokenPair(access_token=access_token, refresh_token=refresh_token)


@router.post(
    "/auth/logout",
    status_code=204,
    tags=["Автентифікація"],
    summary="Вийти та відкликати refresh-токен",
)
def logout(payload: RefreshRequest, session: Session = Depends(get_db_session)) -> None:
    AuthService(session).revoke_refresh_token(payload.refresh_token)


@router.get(
    "/auth/me",
    response_model=UserResponse,
    tags=["Автентифікація"],
    summary="Отримати поточного користувача",
)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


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
    "/users", response_model=list[UserResponse], tags=["Користувачі"], summary="Список користувачів"
)
def list_users(session: Session = Depends(get_db_session)) -> list[User]:
    return UserService(session).list()


@router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    tags=["Користувачі"],
    summary="Отримати користувача",
)
def get_user(user_id: int, session: Session = Depends(get_db_session)) -> User:
    return UserService(session).get(user_id)


@router.patch(
    "/users/{user_id}",
    response_model=UserResponse,
    tags=["Користувачі"],
    summary="Оновити користувача",
)
def update_user(
    user_id: int,
    payload: UserUpdate,
    session: Session = Depends(get_db_session),
) -> User:
    return UserService(session).update(user_id, payload)


@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Користувачі"],
    summary="Видалити користувача",
)
def delete_user(user_id: int, session: Session = Depends(get_db_session)) -> None:
    UserService(session).delete(user_id)


@router.post(
    "/resources",
    response_model=ResourceResponse,
    status_code=201,
    tags=["Ресурси"],
    summary="Додати ресурс",
)
def create_resource(
    payload: ResourceCreate,
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> Resource:
    if payload.owner_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Не можна створювати ресурс іншого користувача")
    return ResourceService(session).create(payload)


@router.get(
    "/resources",
    response_model=Page[ResourceResponse],
    tags=["Ресурси"],
    summary="Список ресурсів",
)
def list_resources(
    session: Session = Depends(get_db_session),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    active: bool | None = None,
    type: Literal["room", "workplace", "accommodation", "equipment"] | None = None,
    search: str | None = Query(default=None, max_length=255),
    sort_by: Literal["id", "title", "hourly_price", "created_at"] = "id",
    sort_order: Literal["asc", "desc"] = "asc",
) -> Page[ResourceResponse]:
    items, total = ResourceService(session).list(
        page=page,
        page_size=page_size,
        active=active,
        resource_type=type,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return Page(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/resources/{resource_id}",
    response_model=ResourceResponse,
    tags=["Ресурси"],
    summary="Отримати ресурс",
)
def get_resource(resource_id: int, session: Session = Depends(get_db_session)) -> Resource:
    return ResourceService(session).get(resource_id)


@router.patch(
    "/resources/{resource_id}",
    response_model=ResourceResponse,
    tags=["Ресурси"],
    summary="Оновити ресурс",
)
def update_resource(
    resource_id: int,
    payload: ResourceUpdate,
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> Resource:
    resource = ResourceService(session).get(resource_id)
    if resource.owner_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Недостатньо прав")
    return ResourceService(session).update(resource_id, payload)


@router.delete(
    "/resources/{resource_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Ресурси"],
    summary="Видалити ресурс",
)
def delete_resource(
    resource_id: int,
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> None:
    resource = ResourceService(session).get(resource_id)
    if resource.owner_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Недостатньо прав")
    ResourceService(session).delete(resource_id)


@router.post(
    "/resources/{resource_id}/photos",
    response_model=ResourceResponse,
    tags=["Файли"],
    summary="Завантажити фотографію ресурсу",
    description="Приймає JPEG, PNG або WebP-файл розміром до 5 МБ.",
)
async def upload_resource_photo(
    resource_id: int,
    file: UploadFile = File(...),
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> Resource:
    resource = ResourceService(session).get(resource_id)
    if resource.owner_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Недостатньо прав")
    url, _ = await FileService().save_image(file)

    import json

    photos = json.loads(resource.photos_json or "[]")
    photos.append(url)
    resource.photos_json = json.dumps(photos)
    ResourceService(session).repository.update(resource)
    return resource


@router.get(
    "/files/{filename}",
    tags=["Файли"],
    summary="Отримати завантажений файл",
)
async def get_uploaded_file(filename: str) -> FileResponse:
    target = FileService().directory / filename
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Файл не знайдено")
    return FileResponse(target)


@router.post(
    "/notifications/reminder",
    status_code=202,
    tags=["Нотифікації"],
    summary="Поставити нагадування у фонову чергу",
)
async def schedule_reminder(
    booking_id: int,
    background_tasks: BackgroundTasks,
) -> dict[str, object]:
    def send_reminder() -> None:
        import time

        time.sleep(1)
        print(f"[нотифікація] Нагадування про бронювання {booking_id} відправлено")

    background_tasks.add_task(send_reminder)
    return {"accepted": True, "booking_id": booking_id}


@router.get(
    "/integrations/exchange-rates",
    tags=["Інтеграції"],
    summary="Отримати курси валют",
)
async def get_exchange_rates(
    base: str = Query(default="EUR", min_length=3, max_length=3),
) -> dict[str, object]:
    try:
        return await exchange_service.get_rates(base)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
