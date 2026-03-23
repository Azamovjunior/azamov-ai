# ============================================================
# keyboards/reply.py — Reply (bottom) keyboard builders
# These keyboards appear at the bottom of the chat
# ============================================================

from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from typing import List


def phone_keyboard() -> ReplyKeyboardMarkup:
    """
    Single button to share contact.
    Shows the user's own phone number to the bot automatically.
    """
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Raqamni ulashish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def main_menu_keyboard(categories: List[dict]) -> ReplyKeyboardMarkup:
    """
    Dynamically build the main menu from DB categories.
    Arranges buttons in rows of 2.
    """
    buttons = []
    row = []
    for i, cat in enumerate(categories):
        label = f"{cat['emoji']} {cat['name']}"
        row.append(KeyboardButton(text=label))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:  # Leftover single button
        buttons.append(row)

    # Always add AI button at the bottom
    buttons.append([KeyboardButton(text="🤖 Azamov AI")])

    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
    )


def remove_keyboard() -> ReplyKeyboardRemove:
    """Remove the reply keyboard."""
    return ReplyKeyboardRemove()


def back_keyboard() -> ReplyKeyboardMarkup:
    """Simple back button."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="⬅️ Ortga")]],
        resize_keyboard=True,
    )
