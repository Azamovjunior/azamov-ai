# ============================================================
# database/queries.py — All SQL query helper functions
# Each function is async and uses the shared db connection
# ============================================================

import logging
from typing import Optional, List, Dict, Any
from database.db import get_db

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════
#  USER QUERIES
# ══════════════════════════════════════════════════════════════

async def upsert_user(user_id: int, username: str, full_name: str) -> None:
    """Insert a new user or update their username/full_name."""
    db = await get_db()
    await db.execute("""
        INSERT INTO users (user_id, username, full_name)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            username  = excluded.username,
            full_name = excluded.full_name
    """, (user_id, username, full_name))
    await db.commit()


async def save_phone(user_id: int, phone: str) -> None:
    """Save or update phone number for a user."""
    db = await get_db()
    await db.execute(
        "UPDATE users SET phone = ? WHERE user_id = ?",
        (phone, user_id)
    )
    await db.commit()


async def get_user(user_id: int) -> Optional[Dict]:
    """Return a single user row or None."""
    db = await get_db()
    cursor = await db.execute(
        "SELECT * FROM users WHERE user_id = ?", (user_id,)
    )
    row = await cursor.fetchone()
    return dict(row) if row else None


async def get_all_users() -> List[Dict]:
    """Return all users as a list of dicts."""
    db = await get_db()
    cursor = await db.execute("SELECT * FROM users ORDER BY join_date DESC")
    rows = await cursor.fetchall()
    return [dict(r) for r in rows]


async def count_users() -> int:
    """Return total user count."""
    db = await get_db()
    cursor = await db.execute("SELECT COUNT(*) FROM users")
    return (await cursor.fetchone())[0]


async def user_has_phone(user_id: int) -> bool:
    """Check if user has already submitted their phone."""
    db = await get_db()
    cursor = await db.execute(
        "SELECT phone FROM users WHERE user_id = ? AND phone IS NOT NULL", (user_id,)
    )
    return await cursor.fetchone() is not None


# ══════════════════════════════════════════════════════════════
#  CHANNEL QUERIES
# ══════════════════════════════════════════════════════════════

async def get_channels() -> List[Dict]:
    """Return all force-subscribe channels."""
    db = await get_db()
    cursor = await db.execute("SELECT * FROM channels")
    rows = await cursor.fetchall()
    return [dict(r) for r in rows]


async def add_channel(channel_id: str, title: str, invite_link: str) -> None:
    db = await get_db()
    await db.execute(
        "INSERT OR IGNORE INTO channels (channel_id, title, invite_link) VALUES (?, ?, ?)",
        (channel_id, title, invite_link)
    )
    await db.commit()


async def delete_channel(channel_id: str) -> None:
    db = await get_db()
    await db.execute("DELETE FROM channels WHERE channel_id = ?", (channel_id,))
    await db.commit()


# ══════════════════════════════════════════════════════════════
#  CATEGORY QUERIES
# ══════════════════════════════════════════════════════════════

async def get_categories() -> List[Dict]:
    """Return all active categories ordered by sort_order."""
    db = await get_db()
    cursor = await db.execute(
        "SELECT * FROM categories WHERE is_active = 1 ORDER BY sort_order"
    )
    rows = await cursor.fetchall()
    return [dict(r) for r in rows]


async def get_category(cat_id: int) -> Optional[Dict]:
    db = await get_db()
    cursor = await db.execute("SELECT * FROM categories WHERE id = ?", (cat_id,))
    row = await cursor.fetchone()
    return dict(row) if row else None


async def add_category(name: str, emoji: str) -> int:
    """Add a new category and return its ID."""
    db = await get_db()
    cursor = await db.execute(
        "INSERT INTO categories (name, emoji) VALUES (?, ?)", (name, emoji)
    )
    await db.commit()
    return cursor.lastrowid


async def delete_category(cat_id: int) -> None:
    db = await get_db()
    await db.execute("DELETE FROM categories WHERE id = ?", (cat_id,))
    await db.commit()


# ══════════════════════════════════════════════════════════════
#  CONTENT QUERIES
# ══════════════════════════════════════════════════════════════

async def add_content(
    category_id: int,
    title: str,
    file_id: str,
    file_type: str,
    caption: str = ""
) -> int:
    """Add a content item and return its ID."""
    db = await get_db()
    cursor = await db.execute("""
        INSERT INTO content (category_id, title, file_id, file_type, caption)
        VALUES (?, ?, ?, ?, ?)
    """, (category_id, title, file_id, file_type, caption))
    await db.commit()
    return cursor.lastrowid


async def get_content_by_category(category_id: int) -> List[Dict]:
    """Return all content items for a given category."""
    db = await get_db()
    cursor = await db.execute(
        "SELECT * FROM content WHERE category_id = ? ORDER BY created_at DESC",
        (category_id,)
    )
    rows = await cursor.fetchall()
    return [dict(r) for r in rows]


async def delete_content(content_id: int) -> None:
    db = await get_db()
    await db.execute("DELETE FROM content WHERE id = ?", (content_id,))
    await db.commit()


# ══════════════════════════════════════════════════════════════
#  ADMIN QUERIES
# ══════════════════════════════════════════════════════════════

async def is_admin(user_id: int) -> bool:
    """Check if user is in the admins table OR in config ADMIN_IDS."""
    from config import settings
    if user_id in settings.admin_ids:
        return True
    db = await get_db()
    cursor = await db.execute("SELECT 1 FROM admins WHERE user_id = ?", (user_id,))
    return await cursor.fetchone() is not None


async def add_admin(user_id: int) -> None:
    db = await get_db()
    await db.execute(
        "INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (user_id,)
    )
    await db.commit()


# ══════════════════════════════════════════════════════════════
#  AI CONVERSATION QUERIES
# ══════════════════════════════════════════════════════════════

async def save_ai_message(user_id: int, role: str, message: str) -> None:
    """Persist a message in the AI conversation history."""
    db = await get_db()
    await db.execute(
        "INSERT INTO ai_conversations (user_id, role, message) VALUES (?, ?, ?)",
        (user_id, role, message)
    )
    await db.commit()


async def get_ai_history(user_id: int, limit: int = 10) -> List[Dict]:
    """Return the last N messages for a user (oldest first)."""
    db = await get_db()
    cursor = await db.execute("""
        SELECT role, message FROM ai_conversations
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT ?
    """, (user_id, limit))
    rows = await cursor.fetchall()
    # Reverse so oldest message comes first (correct chat order)
    return [{"role": r["role"], "content": r["message"]} for r in reversed(rows)]


async def clear_ai_history(user_id: int) -> None:
    """Clear AI conversation history for a user."""
    db = await get_db()
    await db.execute(
        "DELETE FROM ai_conversations WHERE user_id = ?", (user_id,)
    )
    await db.commit()
