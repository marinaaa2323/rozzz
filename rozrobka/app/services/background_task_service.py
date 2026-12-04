from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

logger = logging.getLogger(__name__)
executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="stage4")


class BackgroundTaskService:
    @staticmethod
    async def run(
        operation: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> None:
        loop = asyncio.get_running_loop()
        await asyncio.sleep(0)
        await loop.run_in_executor(executor, lambda: operation(*args, **kwargs))
        logger.info("Фонову задачу завершено: %s", getattr(operation, "__name__", "task"))
