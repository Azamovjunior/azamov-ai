# ============================================================
# keyboards/inline.py — Inline keyboard builders
# Used for subscription check, content navigation, admin panel
# ============================================================

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List


def subscription_keyboard(channels: List[dict]) -> InlineKeyboardMarkup:
    """
    Show channel links + a 'Check subscription' button.
    Each channel gets its own row.
    """
    builder = InlineKeyboardBuilder()

    for ch in channels:
        title = ch.get("title") or ch["channel_id"]
        link = ch.get("invite_link") or f"https://t.me/{ch['channel_id'].lstrip('@')}"
        builder.row(
            InlineKeyboardButton(text=f"📢 {title}", url=link)
        )

    # Check button below all channels
    builder.row(
        InlineKeyboardButton(text="✅ Tekshirish", callback_data="check_subscription")
    )

    return builder.as_markup()


def content_keyboard(content_list: List[dict]) -> InlineKeyboardMarkup:
    """
    List content items inside a category.
    Each item gets a button with its title.
    """
    builder = InlineKeyboardBuilder()

    for item in content_list:
        builder.row(
            InlineKeyboardButton(
                text=f"📄 {item['title'] or 'Kontent'}",
                callback_data=f"content:{item['id']}"
            )
        )

    builder.row(
        InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_menu")
    )

    return builder.as_markup()


# ── Admin Panel Keyboards ─────────────────────────────────────

def admin_main_keyboard() -> InlineKeyboardMarkup:
    """Main admin panel inline keyboard."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin:users"),
        InlineKeyboardButton(text="📊 Statistika", callback_data="admin:stats"),
    )
    builder.row(
        InlineKeyboardButton(text="📥 CSV yuklab olish", callback_data="admin:csv"),
    )
    builder.row(
        InlineKeyboardButton(text="➕ Kategoriya qo'shish", callback_data="admin:add_category"),
    )
    builder.row(
        InlineKeyboardButton(text="📤 Kontent yuklash", callback_data="admin:upload_content"),
    )
    builder.row(
        InlineKeyboardButton(text="❌ Kontent o'chirish", callback_data="admin:delete_content"),
    )
    builder.row(
        InlineKeyboardButton(text="📢 Xabar yuborish (Broadcast)", callback_data="admin:broadcast"),
    )
    return builder.as_markup()


def admin_categories_keyboard(categories: List[dict], action: str) -> InlineKeyboardMarkup:
    """
    List categories for admin to pick one.
    action: 'upload' | 'delete' | 'view'
    """
    builder = InlineKeyboardBuilder()
    for cat in categories:
        builder.row(
            InlineKeyboardButton(
                text=f"{cat['emoji']} {cat['name']}",
                callback_data=f"admin_cat:{action}:{cat['id']}"
            )
        )
    builder.row(
        InlineKeyboardButton(text="⬅️ Ortga", callback_data="admin:back")
    )
    return builder.as_markup()


def admin_content_list_keyboard(content_list: List[dict]) -> InlineKeyboardMarkup:
    """List content for deletion."""
    builder = InlineKeyboardBuilder()
    for item in content_list:
        builder.row(
            InlineKeyboardButton(
                text=f"🗑 {item['title'] or 'ID:' + str(item['id'])}",
                callback_data=f"admin_del_content:{item['id']}"
            )
        )
    builder.row(
        InlineKeyboardButton(text="⬅️ Ortga", callback_data="admin:back")
    )
    return builder.as_markup()


def confirm_keyboard(yes_data: str, no_data: str = "admin:back") -> InlineKeyboardMarkup:
    """Simple yes/no confirmation."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Ha", callback_data=yes_data),
        InlineKeyboardButton(text="❌ Yo'q", callback_data=no_data),
    )
    return builder.as_markup()
