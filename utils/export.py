# ============================================================
# utils/export.py — CSV export utilities for admin panel
# Generates in-memory CSV files for user data download
# ============================================================

import csv
import io
import logging
from database.queries import get_all_users

logger = logging.getLogger(__name__)


async def export_users_csv() -> io.BytesIO:
    """
    Export all users to a CSV file in memory.

    Returns:
        BytesIO buffer ready to send as a Telegram document.
    """
    users = await get_all_users()

    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=["user_id", "username", "full_name", "phone", "join_date", "is_blocked"],
        extrasaction="ignore",
    )
    writer.writeheader()

    for user in users:
        writer.writerow({
            "user_id": user.get("user_id", ""),
            "username": user.get("username") or "",
            "full_name": user.get("full_name") or "",
            "phone": user.get("phone") or "",
            "join_date": user.get("join_date") or "",
            "is_blocked": user.get("is_blocked", 0),
        })

    # Convert to bytes for Telegram
    buffer = io.BytesIO(output.getvalue().encode("utf-8-sig"))  # utf-8-sig for Excel compat
    buffer.name = "users.csv"
    buffer.seek(0)

    logger.info(f"Exported {len(users)} users to CSV.")
    return buffer
