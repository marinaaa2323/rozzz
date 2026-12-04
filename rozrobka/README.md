# Resource Booking Platform

## Stage 1 — project initialization and data model

A FastAPI application for booking rooms, workplaces, accommodation and equipment.
The first stage provides the application skeleton, health endpoint, domain model,
SQLAlchemy data access, Alembic migrations and the repository/service/controller structure.

## Requirements

- Python 3.12 or newer
- pip

## Local setup

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

Health check:

```text
GET http://127.0.0.1:8000/health
```

## Основні API-операції Етапу 2

- `POST /users`, `GET /users`, `GET /users/{id}`, `PATCH /users/{id}`, `DELETE /users/{id}`
- `POST /resources`, `GET /resources`, `GET /resources/{id}`, `PATCH /resources/{id}`, `DELETE /resources/{id}`
- Параметри колекції `/resources`: `page`, `page_size`, `active`, `type`, `search`, `sort_by`, `sort_order`
- Помилки повертаються у форматі RFC 7807/problem details.

## Етап 3 — файли та тестування

- Завантаження фотографій: `POST /resources/{resource_id}/photos`
- Отримання файлу: `GET /files/{filename}`
- Підтримувані формати: JPEG, PNG і WebP.
- Максимальний розмір одного файлу: 5 МБ.
- Інтеграційні тести використовують окрему тимчасову SQLite-базу.

## Етап 4 — фонові задачі та інтеграції

- Конфігурація середовища налаштована через змінні оточення у `.env`.
- Нагадування можна поставити через `POST /notifications/reminder`.
- Курси валют доступні через `GET /integrations/exchange-rates?base=EUR`.
- Зовнішній виклик має timeout і in-memory кеш на 300 секунд.
- Для пошуку бронювань додано індекс `ix_bookings_resource_time_status`.

## Етап 5 — JWT-автентифікація

- Реєстрація: `POST /auth/register`
- Вхід: `POST /auth/login`
- Поточний користувач: `GET /auth/me`
- Оновлення токенів: `POST /auth/refresh`
- Вихід і відкликання: `POST /auth/logout`
- Паролі зберігаються за допомогою Argon2.
- Access-токен має короткий термін дії, refresh-токен можна відкликати.

API documentation:

```text
http://127.0.0.1:8000/docs
```

Run checks:

```powershell
pytest
ruff check .
ruff format --check .
```

## Project structure

```text
app/
  api/             HTTP controllers and dependencies
  models/          SQLAlchemy domain entities
  repositories/    Database access
  schemas/         Pydantic DTOs
  services/        Business logic
  core/            Configuration and database session
alembic/           Database migrations
docs/              Domain documentation and ER diagram
tests/             Application tests
```

## Domain model

See [ER diagram](docs/er-diagram.md).
