import asyncio
from unittest.mock import AsyncMock, Mock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.services.external_exchange_service import ExchangeService

client = TestClient(app)


def test_background_reminder_returns_accepted() -> None:
    response = client.post("/notifications/reminder", params={"booking_id": 42})

    assert response.status_code == 202
    assert response.json() == {"accepted": True, "booking_id": 42}


def test_external_exchange_call_is_cached() -> None:
    service = ExchangeService()
    payload = {
        "base": "EUR",
        "date": "2026-12-04",
        "rates": {"USD": 1.1},
    }

    mock_response = Mock()
    mock_response.raise_for_status = Mock()
    mock_response.json = Mock(return_value=payload)

    mock_get = AsyncMock(return_value=mock_response)
    mock_context = AsyncMock()
    mock_context.__aenter__.return_value.get = mock_get

    with patch(
        "app.services.external_exchange_service.httpx.AsyncClient",
        return_value=mock_context,
    ):
        first = asyncio.run(service.get_rates("EUR"))
        second = asyncio.run(service.get_rates("EUR"))

    assert first["cached"] is False
    assert second["cached"] is True
    assert mock_get.await_count == 1
