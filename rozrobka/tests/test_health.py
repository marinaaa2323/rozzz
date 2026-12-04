from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_resource_crud_pagination_and_problem_response() -> None:
    email = f"{uuid4()}@example.com"
    user_response = client.post(
        "/users",
        json={
            "email": email,
            "password_hash": "secret123",
            "full_name": "Тестовий користувач",
        },
    )
    assert user_response.status_code == 201
    user_id = user_response.json()["id"]

    resource_response = client.post(
        "/resources",
        json={
            "owner_id": user_id,
            "type": "room",
            "title": "Навчальна кімната",
            "description": "Кімната для проєктних занять",
            "photos": ["https://example.com/room.jpg"],
            "hourly_price": 350,
        },
    )
    assert resource_response.status_code == 201
    resource = resource_response.json()
    resource_id = resource["id"]
    assert resource["owner"]["id"] == user_id

    page = client.get(
        "/resources",
        params={
            "page": 1,
            "page_size": 10,
            "type": "room",
            "search": "Навчальна",
            "sort_by": "title",
            "sort_order": "asc",
        },
    )
    assert page.status_code == 200
    assert page.json()["page"] == 1
    assert page.json()["items"]

    updated = client.patch(
        f"/resources/{resource_id}",
        json={"title": "Оновлена кімната", "hourly_price": 400},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Оновлена кімната"
    assert updated.json()["owner"]["id"] == user_id

    missing = client.get("/resources/999999")
    assert missing.status_code == 404
    assert missing.json()["title"] == "Об’єкт не знайдено"
    assert missing.json()["status"] == 404

    invalid = client.post(
        "/users",
        json={"email": "not-an-email", "password_hash": "short", "full_name": ""},
    )
    assert invalid.status_code == 422
    assert invalid.json()["title"] == "Помилка валідації"
    assert "errors" in invalid.json()

    assert client.delete(f"/resources/{resource_id}").status_code == 204
    assert client.delete(f"/users/{user_id}").status_code == 204
