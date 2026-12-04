import json
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.resource import Resource
from app.models.user import User


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_resource_request_updates_database(
    client: TestClient,
    test_session: Session,
) -> None:
    user_response = client.post(
        "/users",
        json={
            "email": "manager@example.com",
            "password": "secret123",
            "full_name": "Марія Коваль",
            "role": "manager",
        },
    )
    assert user_response.status_code == 201
    user_id = user_response.json()["id"]
    assert test_session.scalar(select(User).where(User.email == "manager@example.com"))

    login = client.post(
        "/auth/login",
        json={"email": "manager@example.com", "password": "secret123"},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    resource_response = client.post(
        "/resources",
        json={
            "owner_id": user_id,
            "type": "room",
            "title": "Переговорна №1",
            "description": "Кімната на 8 осіб",
            "photos": [],
            "hourly_price": 350,
        },
        headers=headers,
    )
    assert resource_response.status_code == 201
    resource_id = resource_response.json()["id"]
    assert test_session.get(Resource, resource_id).title == "Переговорна №1"

    updated = client.patch(
        f"/resources/{resource_id}",
        json={"title": "Велика переговорна", "hourly_price": 400},
        headers=headers,
    )
    assert updated.status_code == 200
    test_session.expire_all()
    assert test_session.get(Resource, resource_id).title == "Велика переговорна"

    page = client.get(
        "/resources",
        params={"page": 1, "page_size": 10, "search": "Велика", "sort_by": "title"},
    )
    assert page.status_code == 200
    assert page.json()["total"] == 1


def test_resource_upload_and_invalid_file(
    client: TestClient,
    test_session: Session,
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "upload_directory", str(tmp_path))

    user = client.post(
        "/users",
        json={
            "email": "upload@example.com",
            "password": "secret123",
            "full_name": "Власник",
        },
    ).json()
    login = client.post(
        "/auth/login",
        json={"email": "upload@example.com", "password": "secret123"},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    resource = client.post(
        "/resources",
        json={
            "owner_id": user["id"],
            "type": "room",
            "title": "Кімната",
            "photos": [],
            "hourly_price": 100,
        },
        headers=headers,
    ).json()

    upload = client.post(
        f"/resources/{resource['id']}/photos",
        files={"file": ("room.png", b"\x89PNG\r\n\x1a\nfake-image", "image/png")},
        headers=headers,
    )
    assert upload.status_code == 200
    photo_urls = json.loads(upload.json()["photos_json"])
    assert photo_urls
    filename = Path(photo_urls[0]).name
    downloaded = client.get(f"/files/{filename}")
    assert downloaded.status_code == 200
    assert downloaded.content.startswith(b"\x89PNG")

    invalid = client.post(
        f"/resources/{resource['id']}/photos",
        files={"file": ("notes.txt", b"text", "text/plain")},
        headers=headers,
    )
    assert invalid.status_code == 415
    assert invalid.json()["title"] == "Непідтримуваний формат"


def test_validation_problem_details(client: TestClient) -> None:
    response = client.post(
        "/users",
        json={"email": "invalid", "password": "short", "full_name": ""},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["status"] == 422
    assert body["title"] == "Помилка валідації"
    assert body["errors"]
