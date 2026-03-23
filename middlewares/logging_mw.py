# ============================================================
# middlewares/logging_mw.py — Request logging middleware
# Logs every incoming message/callback for audit & debugging
# ============================================================

import logging
import time
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseMiddleware):
    """
    Logs each incoming update with:
    - User ID & username
    - Update type (message / callback)
    - Content (text or callback data)
    - Processing time
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        start = time.monotonic()

        if isinstance(event, Message):
            user = event.from_user
            logger.info(
                f"MSG | uid={user.id} | @{user.username} | "
                f"text={repr(event.text or '[media]')}"
            )
        elif isinstance(event, CallbackQuery):
            user = event.from_user
            logger.info(
                f"CB  | uid={user.id} | @{user.username} | data={event.data}"
            )

        try:
            result = await handler(event, data)
        except Exception as exc:
            logger.exception(f"❌ Unhandled error: {exc}")
            raise
        finally:
            elapsed = (time.monotonic() - start) * 1000
            logger.debug(f"⏱ Processed in {elapsed:.1f}ms")

        return result
