# ============================================================
# handlers/ai_chat.py — Groq AI chat handler
# /ai command starts AI mode; /ai_clear resets history
# ============================================================

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from handlers.states import AIStates
from keyboards.reply import back_keyboard, main_menu_keyboard
from database.queries import (
    save_ai_message, get_ai_history, clear_ai_history, get_categories
)
from utils.groq_ai import ask_groq

logger = logging.getLogger(__name__)
router = Router()


# ── /ai command — enter AI chat mode ─────────────────────────

@router.message(Command("ai"))
async def cmd_ai(message: Message, state: FSMContext):
    """Start a conversation with Groq AI."""
    await state.set_state(AIStates.chatting)
    await message.answer(
        "🤖 <b>Azamov AI</b> — Groq powered!\n\n"
        "Savolingizni yozing. Men sizga yordam beraman.\n\n"
        "📌 Buyruqlar:\n"
        "/ai_clear — Suhbat tarixini tozalash\n"
        "/menu — Asosiy menyuga qaytish",
        parse_mode="HTML",
        reply_markup=back_keyboard(),
    )


# ── /ai_clear — clear conversation history ───────────────────

@router.message(Command("ai_clear"))
async def cmd_ai_clear(message: Message, state: FSMContext):
    """Clear the user's AI conversation history."""
    await clear_ai_history(message.from_user.id)
    await message.answer(
        "🗑 Suhbat tarixi tozalandi.\n"
        "Yangi suhbatni boshlashingiz mumkin!",
    )


# ── AI chat message handler ───────────────────────────────────

@router.message(AIStates.chatting, F.text)
async def handle_ai_message(message: Message, state: FSMContext, bot: Bot):
    """
    Process user messages in AI chat mode.
    Fetches history from DB, calls Groq, saves response.
    """
    text = message.text.strip()

    # Allow exiting AI mode via back button or /menu
    if text in ("⬅️ Ortga", "/menu"):
        await state.clear()
        categories = await get_categories()
        await message.answer(
            "🏠 Asosiy menyuga qaytdingiz.",
            reply_markup=main_menu_keyboard(categories),
        )
        return

    user_id = message.from_user.id

    # Show typing indicator
    await bot.send_chat_action(message.chat.id, "typing")

    # Get conversation history (last 10 messages for context)
    history = await get_ai_history(user_id, limit=10)

    # Save user message to DB
    await save_ai_message(user_id, "user", text)

    # Call Groq API
    response = await ask_groq(history, text)

    # Save AI response to DB
    await save_ai_message(user_id, "assistant", response)

    await message.answer(
        f"🤖 {response}",
        parse_mode="HTML",
    )


# ── Catch non-text in AI mode ─────────────────────────────────

@router.message(AIStates.chatting)
async def handle_ai_non_text(message: Message):
    """AI only handles text; ignore other content types."""
    await message.answer(
        "🤖 Hozircha faqat matn xabarlarini qabul qilaman.\n"
        "Savolingizni yozing!",
    )
