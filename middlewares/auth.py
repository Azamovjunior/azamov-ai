import logging
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from database.queries import user_has_phone

logger = logging.getLogger(__name__)

ALLOWED_COMMANDS = {"/start"}
ALLOWED_CALLBACKS = {"check_subscription"}


class RegistrationMiddleware(BaseMiddleware):

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:

        user_id = None

        if isinstance(event, Message):
            user_id = event.from_user.id
            text = event.text or ""

            if text.strip() in ALLOWED_COMMANDS:
                return await handler(event, data)

            if event.contact is not None:
                return await handler(event, data)

        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            if event.data in ALLOWED_CALLBACKS:
                return await handler(event, data)

        if user_id:
            has_phone = await user_has_phone(user_id)
            if not has_phone:
                if isinstance(event, Message):
                    await event.answer(
                        "❗ Iltimos, avval /start buyrug'ini yuboring va ro'yxatdan o'ting."
                    )
                elif isinstance(event, CallbackQuery):
                    await event.answer(
                        "❗ Avval /start buyrug'i orqali ro'yxatdan o'ting!",
                        show_alert=True,
                    )
                return

        return await handler(event, data)