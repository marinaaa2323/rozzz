from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError

from app.api.controllers import router
from app.api.errors import (
    http_exception_handler,
    integrity_exception_handler,
    validation_exception_handler,
)

app = FastAPI(
    title="Платформа бронювання ресурсів",
    version="0.1.0",
    description="Система бронювання кімнат, робочих місць, номерів та обладнання.",
    openapi_tags=[
        {
            "name": "Користувачі",
            "description": "Створення користувачів і перегляд зареєстрованих облікових записів.",
        },
        {
            "name": "Ресурси",
            "description": "Керування каталогом доступних для бронювання ресурсів.",
        },
        {
            "name": "Стан системи",
            "description": "Перевірка доступності та працездатності застосунку.",
        },
        {
            "name": "Файли",
            "description": "Завантаження та отримання фотографій ресурсів.",
        },
        {
            "name": "Нотифікації",
            "description": "Фонові нагадування про бронювання.",
        },
        {
            "name": "Інтеграції",
            "description": "Зовнішні REST-сервіси та кешовані дані.",
        },
    ],
)
app.include_router(router)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(IntegrityError, integrity_exception_handler)
