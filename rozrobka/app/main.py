from fastapi import FastAPI

from app.api.controllers import router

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
    ],
)
app.include_router(router)
