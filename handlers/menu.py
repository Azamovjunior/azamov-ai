# ============================================================
# handlers/menu.py — Main menu & category content display
# Handles dynamic category buttons and content delivery
# ============================================================

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from keyboards.inline import content_keyboard
from keyboards.reply import main_menu_keyboard
from database.queries import get_categories, get_category, get_content_by_category

logger = logging.getLogger(__name__)
router = Router()


# ── Main menu re-display ──────────────────────────────────────

@router.message(Command("menu"))
async def cmd_menu(message: Message):
    """Show main menu on /menu command."""
    categories = await get_categories()
    await message.answer(
        "🚀 Azamov AI menyusiga xush kelibsiz!\n\nKerakli bo'limni tanlang:",
        reply_markup=main_menu_keyboard(categories),
    )


# ── Dynamic category button handler ──────────────────────────

@router.message(F.text)
async def handle_menu_button(message: Message, bot: Bot):
    """
    Intercept any text message and check if it matches a category button.
    Category buttons are formatted as '{emoji} {name}'.
    """
    text = message.text.strip()

    # Handle AI chat shortcut via reply keyboard
    if text == "🤖 Azamov AI":
        await message.answer(
            "🤖 <b>Azamov AI</b> bilan suhbat!\n\n"
            "Savolingizni yozing yoki /ai buyrug'ini ishlating.\n"
            "/ai_clear — suhbat tarixini tozalash",
            parse_mode="HTML",
        )
        return

    if text == "⬅️ Ortga":
        categories = await get_categories()
        await message.answer(
            "🏠 Asosiy menyu:",
            reply_markup=main_menu_keyboard(categories),
        )
        return

    # Try to match against DB categories
    categories = await get_categories()
    matched_cat = None

    for cat in categories:
        button_label = f"{cat['emoji']} {cat['name']}"
        if text == button_label:
            matched_cat = cat
            break

    if not matched_cat:
        # Unknown text — ignore silently or give a hint
        await message.answer(
            "❓ Kerakli bo'limni pastdagi tugmalardan tanlang 👇",
            reply_markup=main_menu_keyboard(categories),
        )
        return

    # Load content for this category
    content_list = await get_content_by_category(matched_cat["id"])

    if not content_list:
        await message.answer(
            f"{matched_cat['emoji']} <b>{matched_cat['name']}</b>\n\n"
            "😔 Hozircha bu bo'limda kontent yo'q. Tez orada qo'shiladi!",
            parse_mode="HTML",
        )
        return

    await message.answer(
        f"{matched_cat['emoji']} <b>{matched_cat['name']}</b>\n\n"
        f"📋 Mavjud kontentlar ({len(content_list)} ta):",
        parse_mode="HTML",
        reply_markup=content_keyboard(content_list),
    )


# ── Content item callback ─────────────────────────────────────

@router.callback_query(F.data.startswith("content:"))
async def handle_content_item(callback: CallbackQuery, bot: Bot):
    """
    User selected a specific content item.
    Send the file/video/document based on its type.
    """
    await callback.answer()
    content_id = int(callback.data.split(":")[1])

    # Find the content item across all categories
    from database.db import get_db
    db = await get_db()
    cursor = await db.execute("SELECT * FROM content WHERE id = ?", (content_id,))
    row = await cursor.fetchone()

    if not row:
        await callback.message.answer("❌ Kontent topilmadi.")
        return

    item = dict(row)
    caption = item.get("caption") or item.get("title") or ""
    file_id = item["file_id"]
    file_type = item["file_type"]

    try:
        if file_type == "video":
            await callback.message.answer_video(
                video=file_id,
                caption=caption,
                parse_mode="HTML",
            )
        elif file_type == "photo":
            await callback.message.answer_photo(
                photo=file_id,
                caption=caption,
                parse_mode="HTML",
            )
        elif file_type == "document":
            await callback.message.answer_document(
                document=file_id,
                caption=caption,
                parse_mode="HTML",
            )
        elif file_type == "audio":
            await callback.message.answer_audio(
                audio=file_id,
                caption=caption,
                parse_mode="HTML",
            )
        else:
            # Plain text content
            await callback.message.answer(
                f"📄 <b>{item.get('title', '')}</b>\n\n{caption}",
                parse_mode="HTML",
            )
    except Exception as e:
        logger.error(f"Error sending content {content_id}: {e}")
        await callback.message.answer(
            "❌ Kontenni yuborishda xatolik. Admin bilan bog'laning."
        )
