# ============================================================
# bot.py — Main entry point for Azamov AI Telegram Bot
# Initializes dispatcher, registers routers, starts polling
# ============================================================

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import settings
from database.db import init_db, close_db
from utils.logger import setup_logging

# ── Import all routers ────────────────────────────────────────
from handlers.errors import router as errors_router
from handlers.start import router as start_router
from handlers.ai_chat import router as ai_router
from handlers.admin import router as admin_router
from handlers.menu import router as menu_router

# ── Import middlewares ────────────────────────────────────────
from middlewares.logging_mw import LoggingMiddleware
from middlewares.auth import RegistrationMiddleware

logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Called once when the bot starts."""
    # Ensure DB directory exists
    os.makedirs(os.path.dirname(settings.DATABASE_PATH), exist_ok=True)

    # Initialize database tables
    await init_db()

    me = await bot.get_me()
    logger.info(f"🤖 Bot started: @{me.username} (ID: {me.id})")

    # Notify all admins that bot has restarted
    for admin_id in settings.admin_ids:
        try:
            await bot.send_message(
                admin_id,
                "✅ <b>Azamov AI Bot</b> ishga tushdi!",
                parse_mode="HTML",
            )
        except Exception:
            pass  # Admin may not have started the bot yet


async def on_shutdown(bot: Bot):
    """Called once when the bot shuts down."""
    await close_db()
    logger.info("🛑 Bot stopped. Database connection closed.")


async def main():
    # ── Setup logging first ───────────────────────────────────
    setup_logging()
    logger.info("Starting Azamov AI Bot...")

    # ── Create Bot instance ───────────────────────────────────
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    # ── Create Dispatcher with FSM storage ───────────────────
    # MemoryStorage is fine for development.
    # For production with multiple workers, use RedisStorage.
    dp = Dispatcher(storage=MemoryStorage())

    # ── Register lifecycle hooks ──────────────────────────────
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # ── Register middlewares (order matters!) ─────────────────
    # LoggingMiddleware runs first — logs everything
    dp.message.middleware(LoggingMiddleware())
    dp.callback_query.middleware(LoggingMiddleware())

    # RegistrationMiddleware runs second — blocks unregistered users
    dp.message.middleware(RegistrationMiddleware())
    dp.callback_query.middleware(RegistrationMiddleware())

    # ── Register routers (order matters for priority!) ────────
    # Error handler catches everything — register first
    dp.include_router(errors_router)

    # Start / registration flow — highest priority
    dp.include_router(start_router)

    # Admin panel
    dp.include_router(admin_router)

    # AI chat (before menu to handle AIStates correctly)
    dp.include_router(ai_router)

    # Main menu & content — catches remaining text messages last
    dp.include_router(menu_router)

    # ── Start polling ─────────────────────────────────────────
    logger.info("🚀 Polling started. Press Ctrl+C to stop.")
    try:
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types(),
            drop_pending_updates=True,  # Ignore messages sent while bot was offline
        )
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
