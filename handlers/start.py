# ============================================================
# handlers/start.py — /start command & registration flow
# Handles greeting, phone collection, and subscription check
# ============================================================

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from handlers.states import RegistrationStates
from keyboards.reply import phone_keyboard, main_menu_keyboard, remove_keyboard
from keyboards.inline import subscription_keyboard
from database.queries import (
    upsert_user, save_phone, get_channels, get_categories, user_has_phone
)
from utils.subscription import check_user_subscriptions

logger = logging.getLogger(__name__)
router = Router()


# ── /start command ────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, bot: Bot):
    """
    Entry point for the bot.
    1. Save/update user in DB
    2. If phone not saved → ask for it
    3. If phone saved → check subscriptions → show menu
    """
    user = message.from_user
    username = user.username or user.first_name

    # Persist user to DB (upsert = insert or update)
    await upsert_user(user.id, user.username, user.full_name)

    # Clear any lingering FSM state
    await state.clear()

    # Check if already registered
    if await user_has_phone(user.id):
        # Skip phone step, go straight to subscription check
        await _check_and_show_menu(message, bot, user.id, username)
        return

    # First time — ask for phone number
    await message.answer(
        f"Assalomu alaykum, @{username} 👋\n\n"
        "Botdan foydalanish uchun telefon raqamingizni ulashing 📱",
        reply_markup=phone_keyboard(),
    )
    await state.set_state(RegistrationStates.waiting_phone)


# ── Phone number handler ──────────────────────────────────────

@router.message(RegistrationStates.waiting_phone, F.contact)
async def handle_phone(message: Message, state: FSMContext, bot: Bot):
    """
    User shares their contact.
    Save phone, clear state, then proceed to subscription check.
    """
    contact = message.contact

    # Security: make sure user shares their OWN number
    if contact.user_id != message.from_user.id:
        await message.answer("❗ Iltimos, o'z raqamingizni ulashing.")
        return

    phone = contact.phone_number
    await save_phone(message.from_user.id, phone)
    await state.clear()

    username = message.from_user.username or message.from_user.first_name
    await message.answer(
        f"✅ Raqamingiz saqlandi: <code>{phone}</code>",
        parse_mode="HTML",
        reply_markup=remove_keyboard(),
    )

    # Proceed to subscription / menu
    await _check_and_show_menu(message, bot, message.from_user.id, username)


@router.message(RegistrationStates.waiting_phone)
async def handle_phone_wrong(message: Message):
    """User sent text instead of contact."""
    await message.answer(
        "❗ Iltimos, quyidagi tugma orqali telefon raqamingizni ulashing 👇",
        reply_markup=phone_keyboard(),
    )


# ── Subscription check callback ───────────────────────────────

@router.callback_query(F.data == "check_subscription")
async def handle_check_subscription(callback: CallbackQuery, bot: Bot):
    """User pressed 'Tekshirish' after subscribing to channels."""
    await callback.answer()
    username = callback.from_user.username or callback.from_user.first_name
    await _check_and_show_menu(callback.message, bot, callback.from_user.id, username)


# ── Back to menu callback ─────────────────────────────────────

@router.callback_query(F.data == "back_to_menu")
async def handle_back_to_menu(callback: CallbackQuery, bot: Bot):
    """Return to main menu from content view."""
    await callback.answer()
    username = callback.from_user.username or callback.from_user.first_name
    categories = await get_categories()
    await callback.message.answer(
        "🏠 Asosiy menyu:",
        reply_markup=main_menu_keyboard(categories),
    )


# ── Internal helper ───────────────────────────────────────────

async def _check_and_show_menu(
    message: Message,
    bot: Bot,
    user_id: int,
    username: str,
):
    """
    Check channel subscriptions.
    - If not subscribed → show subscription keyboard
    - If all subscribed → show main menu
    """
    not_subscribed = await check_user_subscriptions(bot, user_id)

    if not_subscribed:
        channels = await get_channels()
        await message.answer(
            "📢 Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:\n\n"
            "Obuna bo'lgach, <b>✅ Tekshirish</b> tugmasini bosing.",
            parse_mode="HTML",
            reply_markup=subscription_keyboard(channels),
        )
        return

    # All good — show main menu
    categories = await get_categories()
    await message.answer(
        f"🚀 Azamov AI menyusiga xush kelibsiz, @{username}!\n\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=main_menu_keyboard(categories),
    )
