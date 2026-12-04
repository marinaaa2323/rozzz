from __future__ import annotations

import time
from typing import Any

import httpx

from app.core.config import settings


class ExchangeService:
    def __init__(self) -> None:
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}

    async def get_rates(self, base: str = "EUR") -> dict[str, Any]:
        base = base.upper()
        now = time.monotonic()
        cached = self._cache.get(base)
        if cached and now - cached[0] < settings.external_cache_ttl_seconds:
            return {**cached[1], "cached": True}

        url = f"{settings.external_api_base_url.rstrip('/')}/latest"
        try:
            async with httpx.AsyncClient(
                timeout=settings.external_api_timeout_seconds,
                follow_redirects=True,
            ) as client:
                response = await client.get(url, params={"from": base})
                response.raise_for_status()
                data = response.json()
        except httpx.TimeoutException as exc:
            raise RuntimeError("Зовнішній сервіс курсів валют не відповідає") from exc
        except httpx.HTTPError as exc:
            raise RuntimeError("Не вдалося отримати курси валют") from exc

        result = {
            "base": data.get("base", base),
            "date": data.get("date"),
            "rates": data.get("rates", {}),
            "cached": False,
        }
        self._cache[base] = (now, result)
        return result


exchange_service = ExchangeService()
