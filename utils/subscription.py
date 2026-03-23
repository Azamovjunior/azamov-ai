# ============================================================
# utils/subscription.py — Channel subscription checker
# Verifies user membership in all required channels via API
# ============================================================

import logging
from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest

from database.queries import get_channels

logger = logging.getLogger(__name__)


async def check_user_subscriptions(bot: Bot, user_id: int) -> list[str]:
    """
    Check each required channel for this user.

    Returns:
        List of channel IDs the user has NOT joined yet.
        Empty list means all subscriptions are OK.
    """
    channels = await get_channels()
    not_subscribed = []

    for ch in channels:
        channel_id = ch["channel_id"]
        try:
            member = await bot.get_chat_member(chat_id=channel_id, user_id=user_id)
            # Statuses that count as "subscribed"
            if member.status in ("member", "administrator", "creator"):
                continue
            not_subscribed.append(channel_id)

        except TelegramForbiddenError:
            # Bot was kicked from the channel — treat as "not subscribed"
            logger.warning(f"Bot has no access to channel {channel_id}")
            not_subscribed.append(channel_id)

        except TelegramBadRequest as e:
            logger.warning(f"Bad request for channel {channel_id}: {e}")
            not_subscribed.append(channel_id)

        except Exception as e:
            logger.error(f"Error checking {channel_id}: {e}")

    return not_subscribed
