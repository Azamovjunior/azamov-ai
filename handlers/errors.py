# ============================================================
# handlers/errors.py — Global error handler
# Catches all unhandled exceptions and logs them
# ============================================================

import logging
from aiogram import Router
from aiogram.types import ErrorEvent

logger = logging.getLogger(__name__)
router = Router()


@router.errors()
async def global_error_handler(event: ErrorEvent):
    """
    Catch any exception not handled by specific handlers.
    Logs the full traceback and notifies the user.
    """
    logger.exception(
        f"❌ Unhandled error | update_id={event.update.update_id} | "
        f"exception={event.exception}",
        exc_info=event.exception,
    )

    # Try to notify the user
    try:
        if event.update.message:
            await event.update.message.answer(
                "⚠️ Xatolik yuz berdi. Iltimos, keyinroq urinib ko'ring.\n"
                "Muammo davom etsa: /start buyrug'ini yuboring."
            )
        elif event.update.callback_query:
            await event.update.callback_query.answer(
                "⚠️ Xatolik yuz berdi. Keyinroq urinib ko'ring.",
                show_alert=True,
            )
    except Exception as e:
        logger.error(f"Could not notify user of error: {e}")
