from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError


def problem_response(
    request: Request,
    status_code: int,
    title: str,
    detail: str,
    *,
    errors: list[dict] | None = None,
) -> JSONResponse:
    body: dict = {
        "type": f"https://developer.mozilla.org/docs/Web/HTTP/Reference/Status/{status_code}",
        "title": title,
        "status": status_code,
        "detail": detail,
        "instance": str(request.url.path),
    }
    if errors:
        body["errors"] = errors
    return JSONResponse(status_code=status_code, content=body)


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    titles = {
        400: "Некоректний запит",
        404: "Об’єкт не знайдено",
        409: "Конфлікт даних",
        422: "Помилка валідації",
        401: "Потрібна автентифікація",
        403: "Недостатньо прав",
        413: "Файл занадто великий",
        415: "Непідтримуваний формат",
    }
    detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    return problem_response(
        request,
        exc.status_code,
        titles.get(exc.status_code, "Помилка запиту"),
        detail,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    errors = [
        {
            "field": ".".join(str(part) for part in error["loc"] if part != "body"),
            "message": error["msg"],
            "code": error["type"],
        }
        for error in exc.errors()
    ]
    return problem_response(
        request,
        422,
        "Помилка валідації",
        "Вхідні дані не пройшли перевірку",
        errors=errors,
    )


async def integrity_exception_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    return problem_response(
        request,
        409,
        "Конфлікт даних",
        "Операція порушує обмеження цілісності",
    )
